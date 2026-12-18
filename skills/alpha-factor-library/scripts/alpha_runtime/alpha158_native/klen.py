import numpy as np
import pandas as pd


def _to_numeric_series(obj: pd.Series) -> pd.Series:
    return pd.to_numeric(obj, errors="coerce")


def _clean_signal(signal: pd.Series) -> pd.Series:
    return signal.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    numerator = _to_numeric_series(numerator)
    denominator = _to_numeric_series(denominator)
    denominator = denominator.where(denominator != 0, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        result = numerator / denominator
    return _clean_signal(result)


def F_alpha158_klen(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    high = _to_numeric_series(quot_df["high"])
    low = _to_numeric_series(quot_df["low"])
    open_ = _to_numeric_series(quot_df["open"])

    signal = _safe_divide(high - low, open_)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_klen": {
        "function": F_alpha158_klen,
        "alpha158_name": "KLEN",
        "category": "kbar",
        "formula": "(high-low)/open",
        "variants": {
            "base": {
                "period": 1
            }
        }
    }
}
