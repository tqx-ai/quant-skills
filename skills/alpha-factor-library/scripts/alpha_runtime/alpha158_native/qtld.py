import numpy as np
import pandas as pd


def _replace_invalid(obj):
    return obj.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator, denominator):
    numerator = pd.Series(numerator, copy=False)
    denominator = pd.Series(denominator, copy=False)
    result = numerator.divide(denominator.where(denominator != 0))
    return _replace_invalid(result)


def F_alpha158_qtld(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    close = pd.to_numeric(quot_df["close"], errors="coerce")
    rolling_quantile = close.rolling(window=period, min_periods=period).quantile(0.2)
    signal = _safe_divide(rolling_quantile, close)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_qtld": {
        "function": F_alpha158_qtld,
        "alpha158_name": "QTLD",
        "category": "volatility",
        "formula": "Quantile(close,N,0.2)/close",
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
