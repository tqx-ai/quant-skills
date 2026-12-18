import numpy as np
import pandas as pd


def _safe_div(numerator, denominator):
    numerator = pd.Series(numerator) if not isinstance(numerator, pd.Series) else numerator
    denominator = pd.Series(denominator, index=numerator.index) if not isinstance(denominator, pd.Series) else denominator
    denominator = denominator.replace(0, np.nan)
    result = numerator / denominator
    return _sanitize_series(result)


def _sanitize_series(series: pd.Series) -> pd.Series:
    return series.replace([np.inf, -np.inf], np.nan)


def F_alpha158_cntd(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    close = pd.to_numeric(quot_df["close"], errors="coerce")
    ref_close = close.shift(1)

    valid = close.notna() & ref_close.notna()
    up = pd.Series(np.where(valid, close > ref_close, np.nan), index=quot_df.index, dtype="float64")
    down = pd.Series(np.where(valid, close < ref_close, np.nan), index=quot_df.index, dtype="float64")

    signal = up.rolling(window=period, min_periods=period).mean() - down.rolling(window=period, min_periods=period).mean()
    signal = _sanitize_series(signal)

    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_cntd": {
        "function": F_alpha158_cntd,
        "alpha158_name": "CNTD",
        "category": "volume_price",
        "formula": "Mean(close>Ref(close,1),N)-Mean(close<Ref(close,1),N)",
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
