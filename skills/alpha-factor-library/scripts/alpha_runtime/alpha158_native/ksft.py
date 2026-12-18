import numpy as np
import pandas as pd


def _to_numeric_series(data: pd.Series, index: pd.Index) -> pd.Series:
    return pd.to_numeric(data, errors="coerce").reindex(index)


def _clean_invalid_values(signal: pd.Series) -> pd.Series:
    return signal.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    numerator = _to_numeric_series(numerator, numerator.index)
    denominator = _to_numeric_series(denominator, numerator.index)
    signal = numerator / denominator.replace(0, np.nan)
    return _clean_invalid_values(signal)


def F_alpha158_ksft(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    open_ = _to_numeric_series(quot_df["open"], quot_df.index)
    high = _to_numeric_series(quot_df["high"], quot_df.index)
    low = _to_numeric_series(quot_df["low"], quot_df.index)
    close = _to_numeric_series(quot_df["close"], quot_df.index)

    signal = _safe_divide(2 * close - high - low, open_)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_ksft": {
        "function": F_alpha158_ksft,
        "alpha158_name": "KSFT",
        "category": "kbar",
        "formula": "(2*close-high-low)/open",
        "variants": {
            "base": {
                "period": 1
            }
        }
    }
}
