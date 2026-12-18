import numpy as np
import pandas as pd


def _sanitize_series(s: pd.Series) -> pd.Series:
    return s.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    denominator = denominator.replace(0, np.nan)
    return _sanitize_series(numerator / denominator)


def F_alpha158_roc(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    close = quot_df["close"]
    signal = _safe_divide(close.shift(period), close)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_roc": {
        "function": F_alpha158_roc,
        "alpha158_name": "ROC",
        "category": "trend",
        "formula": "Ref(close,N)/close",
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
