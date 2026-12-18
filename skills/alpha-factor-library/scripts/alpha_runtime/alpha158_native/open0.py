import numpy as np
import pandas as pd


def _clean_signal(signal: pd.Series) -> pd.Series:
    return signal.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    numerator = pd.to_numeric(numerator, errors="coerce")
    denominator = pd.to_numeric(denominator, errors="coerce")
    denominator = denominator.where(denominator != 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        signal = numerator / denominator
    return _clean_signal(signal)


def F_alpha158_open0(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    signal = _safe_divide(quot_df["open"], quot_df["close"])
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_open0": {
        "function": F_alpha158_open0,
        "alpha158_name": "OPEN0",
        "category": "price",
        "formula": "open/close",
        "variants": {
            "base": {
                "period": 1
            }
        }
    }
}
