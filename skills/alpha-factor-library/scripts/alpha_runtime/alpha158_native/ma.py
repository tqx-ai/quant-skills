import numpy as np
import pandas as pd


def _clean_invalid(x: pd.Series) -> pd.Series:
    return x.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    result = numerator / denominator.replace(0, np.nan)
    return _clean_invalid(result)


def F_alpha158_ma(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    close = quot_df["close"]
    mean_close = close.rolling(window=period, min_periods=period).mean()
    signal = _safe_divide(mean_close, close)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_ma": {
        "function": F_alpha158_ma,
        "alpha158_name": "MA",
        "category": "trend",
        "formula": "Mean(close,N)/close",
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
