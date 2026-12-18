import numpy as np
import pandas as pd


def _clean_series(s: pd.Series) -> pd.Series:
    return s.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    denominator = denominator.where(denominator != 0)
    return _clean_series(numerator / denominator)


def F_alpha158_qtlu(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    close = _clean_series(quot_df["close"].astype(float))
    rolling_quantile = close.rolling(window=period, min_periods=period).quantile(0.8)
    signal = _safe_divide(rolling_quantile, close)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_qtlu": {
        "function": F_alpha158_qtlu,
        "alpha158_name": "QTLU",
        "category": "volatility",
        "formula": "Quantile(close,N,0.8)/close",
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
