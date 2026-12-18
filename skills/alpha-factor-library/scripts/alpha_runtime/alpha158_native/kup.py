import numpy as np
import pandas as pd


def _clean_signal(signal: pd.Series) -> pd.Series:
    signal = pd.Series(signal, index=signal.index if isinstance(signal, pd.Series) else None, dtype="float64")
    return signal.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    numerator = pd.to_numeric(numerator, errors="coerce")
    denominator = pd.to_numeric(denominator, errors="coerce")
    result = numerator.div(denominator.where(denominator != 0))
    return _clean_signal(result)


def F_alpha158_kup(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    open_ = pd.to_numeric(quot_df["open"], errors="coerce")
    high = pd.to_numeric(quot_df["high"], errors="coerce")
    close = pd.to_numeric(quot_df["close"], errors="coerce")

    greater_open_close = pd.Series(np.maximum(open_.to_numpy(), close.to_numpy()), index=quot_df.index)
    signal = _safe_divide(high - greater_open_close, open_)

    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_kup": {
        "function": F_alpha158_kup,
        "alpha158_name": "KUP",
        "category": "kbar",
        "formula": "(high-Greater(open,close))/open",
        "variants": {
            "base": {
                "period": 1
            }
        }
    }
}
