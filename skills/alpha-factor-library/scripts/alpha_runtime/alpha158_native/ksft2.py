import numpy as np
import pandas as pd


def _clean_invalid(x: pd.Series) -> pd.Series:
    return x.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    denominator = denominator.mask(denominator == 0)
    return _clean_invalid(numerator / denominator)


def F_alpha158_ksft2(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    high = quot_df["high"]
    low = quot_df["low"]
    close = quot_df["close"]

    signal = _safe_divide(2 * close - high - low, high - low)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_ksft2": {
        "function": F_alpha158_ksft2,
        "alpha158_name": "KSFT2",
        "category": "kbar",
        "formula": "(2*close-high-low)/(high-low)",
        "variants": {
            "base": {
                "period": 1
            }
        }
    }
}
