import numpy as np
import pandas as pd


def _safe_divide(numerator, denominator):
    numerator = pd.Series(numerator) if not isinstance(numerator, (pd.Series, pd.DataFrame)) else numerator
    denominator = pd.Series(denominator, index=numerator.index) if not isinstance(denominator, (pd.Series, pd.DataFrame)) else denominator
    result = numerator.div(denominator.replace(0, np.nan))
    return _replace_invalid(result)


def _replace_invalid(obj):
    return obj.replace([np.inf, -np.inf], np.nan)


def F_alpha158_cntn(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    if period <= 0:
        raise ValueError("period must be a positive integer")

    close = quot_df["close"]
    ref_close = close.shift(1)

    down = (close < ref_close).astype(float)
    down = down.where(close.notna() & ref_close.notna(), np.nan)

    signal = down.rolling(window=period, min_periods=period).mean()
    signal = _replace_invalid(signal)

    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_cntn": {
        "function": F_alpha158_cntn,
        "alpha158_name": "CNTN",
        "category": "volume_price",
        "formula": "Mean(close<Ref(close,1),N)",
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
