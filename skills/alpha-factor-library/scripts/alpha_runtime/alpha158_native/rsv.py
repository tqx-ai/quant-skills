import numpy as np
import pandas as pd


def _to_numeric_series(df: pd.DataFrame, column: str) -> pd.Series:
    return pd.to_numeric(df[column], errors="coerce")


def _clean_invalid(signal: pd.Series) -> pd.Series:
    return signal.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    denominator = denominator.where(denominator != 0, np.nan)
    return _clean_invalid(numerator / denominator)


def F_alpha158_rsv(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    close = _to_numeric_series(quot_df, "close")
    high = _to_numeric_series(quot_df, "high")
    low = _to_numeric_series(quot_df, "low")

    if period <= 0:
        signal = pd.Series(np.nan, index=quot_df.index, dtype="float64")
        return pd.DataFrame({"signal": signal}, index=quot_df.index)

    rolling_low = low.rolling(window=period, min_periods=period).min()
    rolling_high = high.rolling(window=period, min_periods=period).max()

    signal = _safe_divide(close - rolling_low, rolling_high - rolling_low)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_rsv": {
        "function": F_alpha158_rsv,
        "alpha158_name": "RSV",
        "category": "volatility",
        "formula": "(close-Min(low,N))/(Max(high,N)-Min(low,N))",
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
