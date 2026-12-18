import numpy as np
import pandas as pd


def _clean_invalid(obj):
    return obj.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator, denominator):
    numerator = pd.Series(numerator)
    denominator = pd.Series(denominator)
    result = numerator.div(denominator.where(denominator != 0))
    return _clean_invalid(result)


def F_alpha158_kmid2(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    numerator = quot_df["close"] - quot_df["open"]
    denominator = quot_df["high"] - quot_df["low"]
    signal = _safe_divide(numerator, denominator)
    signal.index = quot_df.index
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_kmid2": {
        "function": F_alpha158_kmid2,
        "alpha158_name": "KMID2",
        "category": "kbar",
        "formula": "(close-open)/(high-low)",
        "variants": {
            "base": {
                "period": 1
            }
        }
    }
}
