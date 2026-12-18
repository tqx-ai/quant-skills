import numpy as np
import pandas as pd


def _clean_invalid(obj):
    return obj.replace([np.inf, -np.inf], np.nan)


def _safe_div(numerator, denominator):
    numerator = _clean_invalid(numerator)
    denominator = _clean_invalid(denominator)
    denominator = denominator.where(denominator != 0)
    return _clean_invalid(numerator / denominator)


def F_alpha158_wvma(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    close = quot_df["close"]
    volume = quot_df["volume"]

    abs_ret = (_safe_div(close, close.shift(1)) - 1.0).abs()
    x = _clean_invalid(abs_ret * volume)

    rolling_std = x.rolling(window=period, min_periods=period).std()
    rolling_mean = x.rolling(window=period, min_periods=period).mean()

    signal = _safe_div(rolling_std, rolling_mean)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_wvma": {
        "function": F_alpha158_wvma,
        "alpha158_name": "WVMA",
        "category": "volume_weighted",
        "formula": "Std(Abs(close/Ref(close,1)-1)*volume,N)/Mean(Abs(close/Ref(close,1)-1)*volume,N)",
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
