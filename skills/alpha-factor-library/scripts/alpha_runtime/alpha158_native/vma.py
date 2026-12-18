import numpy as np
import pandas as pd


def _sanitize_series(s: pd.Series) -> pd.Series:
    return s.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    numerator = _sanitize_series(numerator)
    denominator = _sanitize_series(denominator)
    result = numerator / denominator.replace(0, np.nan)
    return _sanitize_series(result)


def F_alpha158_vma(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    volume = _sanitize_series(quot_df["volume"])
    mean_volume = volume.rolling(window=period, min_periods=period).mean()
    signal = _safe_divide(mean_volume, volume)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_vma": {
        "function": F_alpha158_vma,
        "alpha158_name": "VMA",
        "category": "volume",
        "formula": "Mean(volume,N)/volume",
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
