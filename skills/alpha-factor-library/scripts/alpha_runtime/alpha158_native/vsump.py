import numpy as np
import pandas as pd


def _clean_series(s: pd.Series) -> pd.Series:
    return s.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    denominator = denominator.mask(denominator == 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        result = numerator / denominator
    return _clean_series(result)


def F_alpha158_vsump(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    volume = pd.to_numeric(quot_df["volume"], errors="coerce")
    delta = volume - volume.shift(1)

    numerator = delta.clip(lower=0).rolling(window=period, min_periods=period).sum()
    denominator = delta.abs().rolling(window=period, min_periods=period).sum()

    signal = _safe_divide(numerator, denominator)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_vsump": {
        "function": F_alpha158_vsump,
        "alpha158_name": "VSUMP",
        "category": "volume_weighted",
        "formula": "Sum(Greater(volume-Ref(volume,1),0),N)/Sum(Abs(volume-Ref(volume,1)),N)",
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
