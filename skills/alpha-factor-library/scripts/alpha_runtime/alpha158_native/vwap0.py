import numpy as np
import pandas as pd


def _as_float_series(df: pd.DataFrame, column: str) -> pd.Series:
    if column not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[column], errors="coerce").astype("float64")


def _clean_series(s: pd.Series) -> pd.Series:
    return s.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    numerator = _clean_series(numerator)
    denominator = _clean_series(denominator)
    out = pd.Series(np.nan, index=numerator.index, dtype="float64")
    mask = denominator.notna() & numerator.notna() & (denominator != 0.0)
    out.loc[mask] = numerator.loc[mask] / denominator.loc[mask]
    return _clean_series(out)


def F_alpha158_vwap0(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    vwap = _as_float_series(quot_df, "vwap")
    close = _as_float_series(quot_df, "close")
    signal = _safe_divide(vwap, close)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_vwap0": {
        "function": F_alpha158_vwap0,
        "alpha158_name": "VWAP0",
        "category": "price",
        "formula": "vwap/close",
        "variants": {
            "base": {
                "period": 1
            }
        }
    }
}
