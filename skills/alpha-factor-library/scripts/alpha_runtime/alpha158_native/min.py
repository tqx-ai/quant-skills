import numpy as np
import pandas as pd


def _clean_series(s: pd.Series) -> pd.Series:
    return s.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    numerator = _clean_series(numerator)
    denominator = _clean_series(denominator)
    result = numerator.divide(denominator.where(denominator != 0))
    return _clean_series(result)


def F_alpha158_min(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    low = _clean_series(quot_df["low"])
    close = _clean_series(quot_df["close"])

    rolling_min_low = low.rolling(window=period, min_periods=period).min()
    signal = _safe_divide(rolling_min_low, close)

    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_min": {
        "function": F_alpha158_min,
        "alpha158_name": "MIN",
        "category": "volatility",
        "formula": "Min(low,N)/close",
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
