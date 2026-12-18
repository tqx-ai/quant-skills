import numpy as np
import pandas as pd


def _invalid_to_nan(obj):
    return obj.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator, denominator):
    with np.errstate(divide="ignore", invalid="ignore"):
        result = numerator / denominator
    return _invalid_to_nan(result)


def _rolling_idxmax_age(series: pd.Series, period: int) -> pd.Series:
    def _age(values: np.ndarray) -> float:
        max_value = np.nanmax(values)
        pos = np.flatnonzero(values == max_value)
        if pos.size == 0:
            return np.nan
        return float(values.size - 1 - pos[-1])

    return series.rolling(window=period, min_periods=period).apply(_age, raw=True)


def F_alpha158_imax(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    if period <= 0:
        raise ValueError("period must be a positive integer")

    high = _invalid_to_nan(quot_df["high"].astype(float))
    idxmax_age = _rolling_idxmax_age(high, period)
    signal = _safe_divide(idxmax_age, float(period))

    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_imax": {
        "function": F_alpha158_imax,
        "alpha158_name": "IMAX",
        "category": "timing",
        "formula": "IdxMax(high,N)/N",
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
