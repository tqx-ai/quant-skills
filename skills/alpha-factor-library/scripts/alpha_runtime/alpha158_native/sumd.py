import numpy as np
import pandas as pd


def _sanitize_signal(signal: pd.Series) -> pd.Series:
    return signal.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    denominator = denominator.replace(0, np.nan)
    return _sanitize_signal(numerator / denominator)


def F_alpha158_sumd(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    close = quot_df["close"].astype(float)
    diff = close - close.shift(1)

    pos = (diff > 0).astype(float)
    neg = ((close.shift(1) - close) > 0).astype(float)

    numerator = pos.rolling(window=period, min_periods=period).sum() - neg.rolling(window=period, min_periods=period).sum()
    denominator = diff.abs().rolling(window=period, min_periods=period).sum()

    signal = _safe_divide(numerator, denominator)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_sumd": {
        "function": F_alpha158_sumd,
        "alpha158_name": "SUMD",
        "category": "volume_price",
        "formula": "(Sum(Greater(close-Ref(close,1),0),N)-Sum(Greater(Ref(close,1)-close,0),N))/Sum(Abs(close-Ref(close,1)),N)",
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
