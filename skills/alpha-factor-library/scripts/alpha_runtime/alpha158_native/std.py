import numpy as np
import pandas as pd


def _clean_signal(signal: pd.Series) -> pd.Series:
    return signal.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    denominator = denominator.mask(denominator == 0)
    return _clean_signal(numerator / denominator)


def F_alpha158_std(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    close = quot_df["close"].astype(float)
    rolling_std = close.rolling(window=period, min_periods=period).std()
    signal = _safe_divide(rolling_std, close)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_std": {
        "function": F_alpha158_std,
        "alpha158_name": "STD",
        "category": "volatility",
        "formula": "Std(close,N)/close",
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
