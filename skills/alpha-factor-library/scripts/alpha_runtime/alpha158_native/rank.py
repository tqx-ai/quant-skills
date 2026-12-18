import numpy as np
import pandas as pd


def _replace_invalid(obj):
    return obj.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator, denominator):
    numerator = _replace_invalid(numerator)
    denominator = _replace_invalid(denominator)
    return (numerator / denominator).where(denominator != 0)


def _rolling_percentile_rank_last(values: np.ndarray) -> float:
    last = values[-1]
    if not np.isfinite(last) or not np.all(np.isfinite(values)):
        return np.nan
    less = np.sum(values < last)
    equal = np.sum(values == last)
    return (less + (equal + 1.0) / 2.0) / values.size


def F_alpha158_rank(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    close = _replace_invalid(quot_df["close"].astype(float))
    signal = close.rolling(window=period, min_periods=period).apply(
        _rolling_percentile_rank_last,
        raw=True,
    )
    signal = _replace_invalid(signal)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_rank": {
        "function": F_alpha158_rank,
        "alpha158_name": "RANK",
        "category": "volatility",
        "formula": "Rank(close,N)",
        "variants": {
            "p5": {
                "period": 5
            },
            "p10": {
                "period": 10
            },
            "p20": {
                "period": 20
            },
            "p30": {
                "period": 30
            },
            "p60": {
                "period": 60
            }
        }
    }
}
