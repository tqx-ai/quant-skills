import numpy as np
import pandas as pd


def _to_numeric_series(obj: pd.Series) -> pd.Series:
    return pd.to_numeric(obj, errors="coerce")


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    numerator = _to_numeric_series(numerator)
    denominator = _to_numeric_series(denominator)
    result = numerator / denominator.replace(0, np.nan)
    return _clean_invalid(result)


def _clean_invalid(series: pd.Series) -> pd.Series:
    return series.replace([np.inf, -np.inf], np.nan)


def F_alpha158_kmid(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    open_ = _to_numeric_series(quot_df["open"])
    close = _to_numeric_series(quot_df["close"])
    signal = _safe_divide(close - open_, open_)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_kmid": {
        "function": F_alpha158_kmid,
        "alpha158_name": "KMID",
        "category": "kbar",
        "formula": "(close-open)/open",
        "variants": {
            "base": {
                "period": 1
            }
        }
    }
}
