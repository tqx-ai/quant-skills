import numpy as np
import pandas as pd


def _safe_divide(numerator, denominator):
    numerator = pd.Series(numerator) if not isinstance(numerator, (pd.Series, pd.DataFrame)) else numerator
    denominator = pd.Series(denominator, index=numerator.index) if not isinstance(denominator, (pd.Series, pd.DataFrame)) else denominator
    result = numerator.divide(denominator.replace(0, np.nan))
    return _clean_invalid(result)


def _clean_invalid(x):
    return x.replace([np.inf, -np.inf], np.nan)


def F_alpha158_cntp(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    if period <= 0:
        raise ValueError("period must be a positive integer")

    close = quot_df["close"]
    prev_close = close.shift(1)

    up = close.gt(prev_close).astype(float)
    up = up.where(close.notna() & prev_close.notna())

    signal = up.rolling(window=period, min_periods=period).mean()
    signal = _clean_invalid(signal)

    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_cntp": {
        "function": F_alpha158_cntp,
        "alpha158_name": "CNTP",
        "category": "volume_price",
        "formula": "Mean(close>Ref(close,1),N)",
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
