import numpy as np
import pandas as pd


def _clean_series(series: pd.Series) -> pd.Series:
    return series.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    denominator = denominator.where(denominator != 0, np.nan)
    return _clean_series(numerator / denominator)


def F_alpha158_klow(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    open_ = quot_df["open"]
    close = quot_df["close"]
    low = quot_df["low"]

    less_open_close = np.minimum(open_, close)
    signal = _safe_divide(less_open_close - low, open_)

    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_klow": {
        "function": F_alpha158_klow,
        "alpha158_name": "KLOW",
        "category": "kbar",
        "formula": "(Less(open,close)-low)/open",
        "variants": {
            "base": {
                "period": 1
            }
        }
    }
}
