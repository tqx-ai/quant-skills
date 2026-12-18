import numpy as np
import pandas as pd


def _clean_invalid(obj):
    return obj.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator, denominator):
    denominator = denominator.where(denominator != 0)
    return _clean_invalid(numerator / denominator)


def F_alpha158_vsumn(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    volume = pd.to_numeric(quot_df["volume"], errors="coerce")

    ref_volume = volume.shift(1)
    neg_change_magnitude = (ref_volume - volume).clip(lower=0)
    abs_change_magnitude = (volume - ref_volume).abs()

    numerator = neg_change_magnitude.rolling(window=period, min_periods=period).sum()
    denominator = abs_change_magnitude.rolling(window=period, min_periods=period).sum()

    signal = _safe_divide(numerator, denominator)
    signal = _clean_invalid(signal)

    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_vsumn": {
        "function": F_alpha158_vsumn,
        "alpha158_name": "VSUMN",
        "category": "volume_weighted",
        "formula": "Sum(Greater(Ref(volume,1)-volume,0),N)/Sum(Abs(volume-Ref(volume,1)),N)",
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
