import numpy as np
import pandas as pd


def _clean_series(s: pd.Series) -> pd.Series:
    return s.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    denominator = denominator.where(denominator != 0)
    return _clean_series(numerator / denominator)


def F_alpha158_sumn(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    close = quot_df["close"].astype(float)

    prev_close = close.shift(1)
    down_move = pd.Series(
        np.maximum(prev_close - close, 0.0),
        index=quot_df.index,
        dtype=float,
    )
    abs_move = (close - prev_close).abs()

    numerator = down_move.rolling(window=period, min_periods=period).sum()
    denominator = abs_move.rolling(window=period, min_periods=period).sum()

    signal = _safe_divide(numerator, denominator)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_sumn": {
        "function": F_alpha158_sumn,
        "alpha158_name": "SUMN",
        "category": "volume_price",
        "formula": "Sum(Greater(Ref(close,1)-close,0),N)/Sum(Abs(close-Ref(close,1)),N)",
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
