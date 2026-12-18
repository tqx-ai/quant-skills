import numpy as np
import pandas as pd


def _clean_invalid_values(obj):
    return obj.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator, denominator):
    denominator = denominator.replace(0, np.nan)
    return _clean_invalid_values(numerator / denominator)


def F_alpha158_vstd(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    volume = quot_df["volume"]
    vol_std = volume.rolling(window=period, min_periods=period).std()
    signal = _safe_divide(vol_std, volume)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_vstd": {
        "function": F_alpha158_vstd,
        "alpha158_name": "VSTD",
        "category": "volume",
        "formula": "Std(volume,N)/volume",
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
