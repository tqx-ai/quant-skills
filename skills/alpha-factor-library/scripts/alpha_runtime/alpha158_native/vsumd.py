import numpy as np
import pandas as pd


def _clean_invalid(x: pd.Series) -> pd.Series:
    return x.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    result = numerator.divide(denominator.where(denominator != 0))
    return _clean_invalid(result)


def F_alpha158_vsumd(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    if period <= 0:
        raise ValueError("period must be a positive integer")

    volume = pd.to_numeric(quot_df["volume"], errors="coerce")
    delta = volume - volume.shift(1)

    pos = delta.clip(lower=0)
    neg = (-delta).clip(lower=0)
    abs_delta = delta.abs()

    pos_sum = pos.rolling(window=period, min_periods=period).sum()
    neg_sum = neg.rolling(window=period, min_periods=period).sum()
    abs_sum = abs_delta.rolling(window=period, min_periods=period).sum()

    signal = _safe_divide(pos_sum - neg_sum, abs_sum)

    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_vsumd": {
        "function": F_alpha158_vsumd,
        "alpha158_name": "VSUMD",
        "category": "volume_weighted",
        "formula": "(Sum(Greater(volume-Ref(volume,1),0),N)-Sum(Greater(Ref(volume,1)-volume,0),N))/Sum(Abs(volume-Ref(volume,1)),N)",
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
