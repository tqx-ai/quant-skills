import numpy as np
import pandas as pd


def _to_numeric_series(obj: pd.Series) -> pd.Series:
    return pd.to_numeric(obj, errors="coerce")


def _clean_invalid_values(signal: pd.Series) -> pd.Series:
    return signal.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    numerator = _to_numeric_series(numerator)
    denominator = _to_numeric_series(denominator)
    denominator = denominator.where(denominator != 0, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        result = numerator / denominator
    return _clean_invalid_values(result)


def F_alpha158_kup2(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    open_ = _to_numeric_series(quot_df["open"])
    high = _to_numeric_series(quot_df["high"])
    low = _to_numeric_series(quot_df["low"])
    close = _to_numeric_series(quot_df["close"])

    greater_open_close = np.maximum(open_, close)
    signal = _safe_divide(high - greater_open_close, high - low)

    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_kup2": {
        "function": F_alpha158_kup2,
        "alpha158_name": "KUP2",
        "category": "kbar",
        "formula": "(high-Greater(open,close))/(high-low)",
        "variants": {
            "base": {
                "period": 1
            }
        }
    }
}
