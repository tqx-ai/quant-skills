import numpy as np
import pandas as pd


def _clean_signal(signal: pd.Series) -> pd.Series:
    return signal.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    denominator = denominator.where(denominator != 0, np.nan)
    return _clean_signal(numerator / denominator)


def F_alpha158_klow2(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    lower_price = np.minimum(quot_df["open"], quot_df["close"])
    numerator = lower_price - quot_df["low"]
    denominator = quot_df["high"] - quot_df["low"]
    signal = _safe_divide(numerator, denominator)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_klow2": {
        "function": F_alpha158_klow2,
        "alpha158_name": "KLOW2",
        "category": "kbar",
        "formula": "(Less(open,close)-low)/(high-low)",
        "variants": {
            "base": {
                "period": 1
            }
        }
    }
}
