import numpy as np
import pandas as pd


def _clean_series(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s, errors="coerce").replace([np.inf, -np.inf], np.nan)


def _safe_divide(a, b) -> pd.Series:
    if np.isscalar(b):
        if b == 0 or not np.isfinite(b):
            return pd.Series(np.nan, index=a.index if isinstance(a, pd.Series) else None)
        out = a / b
    else:
        out = a.divide(b)
        out = out.mask(b == 0)
    return out.replace([np.inf, -np.inf], np.nan)


def _rolling_idxmin_age(s: pd.Series, period: int) -> pd.Series:
    def _age(x: np.ndarray) -> float:
        if np.isnan(x).any():
            return np.nan
        return float(len(x) - 1 - np.argmin(x))

    return s.rolling(window=period, min_periods=period).apply(_age, raw=True)


def F_alpha158_imin(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    period = int(period)
    if period <= 0:
        signal = pd.Series(np.nan, index=quot_df.index)
        return pd.DataFrame({"signal": signal}, index=quot_df.index)

    low = _clean_series(quot_df["low"])
    idxmin_age = _rolling_idxmin_age(low, period)
    signal = _safe_divide(idxmin_age, period)

    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_imin": {
        "function": F_alpha158_imin,
        "alpha158_name": "IMIN",
        "category": "timing",
        "formula": "IdxMin(low,N)/N",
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
