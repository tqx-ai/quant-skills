import numpy as np
import pandas as pd


def _clean_series(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s, errors="coerce").replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator, denominator):
    num = pd.Series(numerator) if not isinstance(numerator, pd.Series) else numerator
    with np.errstate(divide="ignore", invalid="ignore"):
        out = num / denominator
    return out.replace([np.inf, -np.inf], np.nan)


def _rolling_idxmax_age(s: pd.Series, period: int) -> pd.Series:
    s = _clean_series(s)
    if period <= 0:
        return pd.Series(np.nan, index=s.index, dtype="float64")

    def _age(x: np.ndarray) -> float:
        if np.any(~np.isfinite(x)):
            return np.nan
        return float(np.argmax(x[::-1]))

    return s.rolling(window=period, min_periods=period).apply(_age, raw=True)


def _rolling_idxmin_age(s: pd.Series, period: int) -> pd.Series:
    s = _clean_series(s)
    if period <= 0:
        return pd.Series(np.nan, index=s.index, dtype="float64")

    def _age(x: np.ndarray) -> float:
        if np.any(~np.isfinite(x)):
            return np.nan
        return float(np.argmin(x[::-1]))

    return s.rolling(window=period, min_periods=period).apply(_age, raw=True)


def F_alpha158_imxd(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    high_age = _rolling_idxmax_age(quot_df["high"], period)
    low_age = _rolling_idxmin_age(quot_df["low"], period)
    signal = _safe_divide(high_age - low_age, period)
    signal = signal.reindex(quot_df.index).replace([np.inf, -np.inf], np.nan)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_imxd": {
        "function": F_alpha158_imxd,
        "alpha158_name": "IMXD",
        "category": "timing",
        "formula": "(IdxMax(high,N)-IdxMin(low,N))/N",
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
