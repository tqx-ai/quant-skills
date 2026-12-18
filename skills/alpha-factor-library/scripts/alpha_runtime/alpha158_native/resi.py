import numpy as np
import pandas as pd


def _clean_series(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s, errors="coerce").astype(float).replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    numerator = _clean_series(numerator)
    denominator = _clean_series(denominator)
    out = pd.Series(np.nan, index=numerator.index, dtype=float)
    valid = numerator.notna() & denominator.notna() & (denominator != 0.0)
    out.loc[valid] = numerator.loc[valid] / denominator.loc[valid]
    return out.replace([np.inf, -np.inf], np.nan)


def _rolling_residual(y: pd.Series, period: int) -> pd.Series:
    y = _clean_series(y)
    n = int(period)

    if n < 1:
        return pd.Series(np.nan, index=y.index, dtype=float)

    if n == 1:
        return pd.Series(0.0, index=y.index, dtype=float).where(y.notna())

    t = pd.Series(np.arange(len(y), dtype=float), index=y.index)
    sum_y = y.rolling(n, min_periods=n).sum()
    sum_ty = (t * y).rolling(n, min_periods=n).sum()

    start = t - (n - 1)
    sum_xy = sum_ty - start * sum_y

    mean_x = (n - 1) / 2.0
    mean_y = sum_y / n
    ss_x = n * (n * n - 1) / 12.0

    slope = (sum_xy - mean_x * sum_y) / ss_x
    y_hat = mean_y + slope * ((n - 1) - mean_x)
    residual = y - y_hat

    return residual.replace([np.inf, -np.inf], np.nan)


def F_alpha158_resi(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    close = _clean_series(quot_df["close"])
    residual = _rolling_residual(close, int(period))
    signal = _safe_divide(residual, close)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_resi": {
        "function": F_alpha158_resi,
        "alpha158_name": "RESI",
        "category": "trend",
        "formula": "Resi(close,N)/close",
        "variants": {
            "p5": {"period": 5},
            "p10": {"period": 10},
            "p20": {"period": 20},
            "p30": {"period": 30},
            "p60": {"period": 60},
        },
    }
}
