import numpy as np
import pandas as pd


def _clean_signal(signal: pd.Series) -> pd.Series:
    return signal.replace([np.inf, -np.inf], np.nan)


def _safe_div(numerator, denominator):
    denominator = denominator.replace(0, np.nan) if isinstance(denominator, pd.Series) else denominator
    out = numerator / denominator
    return _clean_signal(out) if isinstance(out, pd.Series) else out


def _rolling_lr_components(y: pd.Series, period: int):
    y = pd.to_numeric(y, errors="coerce")
    if period < 2:
        nan = pd.Series(np.nan, index=y.index, dtype="float64")
        return nan, nan, nan, nan

    n = float(period)
    pos = pd.Series(np.arange(len(y), dtype="float64"), index=y.index)

    sum_x = n * (n - 1.0) / 2.0
    sum_x2 = n * (n - 1.0) * (2.0 * n - 1.0) / 6.0
    ss_xx = sum_x2 - sum_x * sum_x / n

    sum_y = y.rolling(period, min_periods=period).sum()
    sum_y2 = (y * y).rolling(period, min_periods=period).sum()
    sum_py = (pos * y).rolling(period, min_periods=period).sum()

    start_pos = pos - (period - 1.0)
    sum_xy = sum_py - start_pos * sum_y

    ss_xy = sum_xy - sum_x * sum_y / n
    ss_yy = sum_y2 - sum_y * sum_y / n

    slope = _safe_div(ss_xy, ss_xx)
    intercept = (sum_y - slope * sum_x) / n
    r2 = _safe_div(ss_xy * ss_xy, ss_xx * ss_yy).clip(lower=0.0, upper=1.0)

    y_hat_last = intercept + slope * (period - 1.0)
    residual = y - y_hat_last
    residual[sum_y.isna()] = np.nan

    return _clean_signal(slope), _clean_signal(r2), _clean_signal(residual), _clean_signal(intercept)


def _rolling_rsquare(y: pd.Series, period: int) -> pd.Series:
    _, r2, _, _ = _rolling_lr_components(y, period)
    return r2


def _rolling_idx_age(y: pd.Series, period: int, mode: str) -> pd.Series:
    if period < 1:
        return pd.Series(np.nan, index=y.index, dtype="float64")

    def _age(arr):
        idx = np.nanargmax(arr) if mode == "max" else np.nanargmin(arr)
        return float(len(arr) - 1 - idx)

    return y.rolling(period, min_periods=period).apply(_age, raw=True)


def F_alpha158_rsqr(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    close = pd.to_numeric(quot_df["close"], errors="coerce")
    signal = _rolling_rsquare(close, int(period))
    signal = _clean_signal(signal)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_rsqr": {
        "function": F_alpha158_rsqr,
        "alpha158_name": "RSQR",
        "category": "trend",
        "formula": "Rsquare(close,N)",
        "variants": {
            "p5": {
                "period": 5
            },
            "p10": {
                "period": 10
            },
            "p20": {
                "period": 20
            },
            "p30": {
                "period": 30
            },
            "p60": {
                "period": 60
            }
        }
    }
}
