import numpy as np
import pandas as pd


def _clean_invalid_values(obj):
    return obj.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator, denominator):
    numerator = pd.Series(numerator)
    denominator = pd.Series(denominator)
    result = numerator.div(denominator.where(denominator != 0))
    return _clean_invalid_values(result)


def F_alpha158_max(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    high_max = quot_df["high"].rolling(window=period, min_periods=period).max()
    signal = _safe_divide(high_max, quot_df["close"])
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_max": {
        "function": F_alpha158_max,
        "alpha158_name": "MAX",
        "category": "volatility",
        "formula": "Max(high,N)/close",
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
