import numpy as np
import pandas as pd


def _to_numeric_series(df: pd.DataFrame, column: str) -> pd.Series:
    return pd.to_numeric(df[column], errors="coerce")


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    denominator = denominator.where(denominator != 0)
    result = numerator / denominator
    return result.replace([np.inf, -np.inf], np.nan)


def _clean_signal(signal: pd.Series) -> pd.Series:
    return signal.replace([np.inf, -np.inf], np.nan)


def F_alpha158_high0(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    high = _to_numeric_series(quot_df, "high")
    close = _to_numeric_series(quot_df, "close")

    signal = _safe_divide(high, close)
    signal = _clean_signal(signal)

    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_high0": {
        "function": F_alpha158_high0,
        "alpha158_name": "HIGH0",
        "category": "price",
        "formula": "high/close",
        "variants": {
            "base": {
                "period": 1
            }
        }
    }
}
