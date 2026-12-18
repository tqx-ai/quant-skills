import numpy as np
import pandas as pd


def _clean_invalid(obj):
    return obj.replace([np.inf, -np.inf], np.nan)


def _as_numeric_series(df: pd.DataFrame, column: str) -> pd.Series:
    return pd.to_numeric(df[column], errors="coerce")


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    denominator = denominator.mask(denominator == 0)
    return _clean_invalid(numerator.div(denominator))


def F_alpha158_low0(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    low = _as_numeric_series(quot_df, "low")
    close = _as_numeric_series(quot_df, "close")

    signal = _safe_divide(low, close)

    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_low0": {
        "function": F_alpha158_low0,
        "alpha158_name": "LOW0",
        "category": "price",
        "formula": "low/close",
        "variants": {
            "base": {
                "period": 1
            }
        }
    }
}
