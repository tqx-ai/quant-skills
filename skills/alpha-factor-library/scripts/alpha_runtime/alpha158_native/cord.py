import numpy as np
import pandas as pd


def _to_numeric_series(obj: pd.Series) -> pd.Series:
    return pd.to_numeric(obj, errors="coerce")


def _clean_invalid(s: pd.Series) -> pd.Series:
    return s.replace([np.inf, -np.inf], np.nan)


def _safe_div(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    numerator = _to_numeric_series(numerator)
    denominator = _to_numeric_series(denominator)
    out = numerator / denominator.where(denominator != 0)
    return _clean_invalid(out)


def F_alpha158_cord(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    close = _to_numeric_series(quot_df["close"])
    volume = _to_numeric_series(quot_df["volume"])

    close_ratio = _safe_div(close, close.shift(1))
    volume_ratio = _safe_div(volume, volume.shift(1))

    log_arg = volume_ratio + 1.0
    log_volume_ratio = pd.Series(
        np.where(log_arg > 0, np.log(log_arg), np.nan),
        index=quot_df.index,
    )
    log_volume_ratio = _clean_invalid(log_volume_ratio)

    signal = close_ratio.rolling(window=period, min_periods=period).corr(log_volume_ratio)
    signal = _clean_invalid(signal)

    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_cord": {
        "function": F_alpha158_cord,
        "alpha158_name": "CORD",
        "category": "volume_price",
        "formula": "Corr(close/Ref(close,1),Log(volume/Ref(volume,1)+1),N)",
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
