import numpy as np
import pandas as pd


def _replace_invalid(obj):
    return obj.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator, denominator):
    numerator = _replace_invalid(numerator)
    denominator = _replace_invalid(denominator)
    result = numerator.divide(denominator)
    result = result.mask(denominator == 0)
    return _replace_invalid(result)


def _rolling_slope(series: pd.Series, period: int) -> pd.Series:
    series = _replace_invalid(series.astype(float))
    if period < 2:
        return pd.Series(np.nan, index=series.index, dtype=float)

    n = int(period)
    pos = pd.Series(np.arange(len(series), dtype=float), index=series.index)

    sum_y = series.rolling(window=n, min_periods=n).sum()
    sum_xy_global = (series * pos).rolling(window=n, min_periods=n).sum()

    start_pos = pos - n + 1.0
    sum_xy_local = sum_xy_global - start_pos * sum_y

    sum_x = n * (n - 1.0) / 2.0
    sum_x2 = n * (n - 1.0) * (2.0 * n - 1.0) / 6.0
    denom = sum_x2 - (sum_x * sum_x) / n

    slope = (sum_xy_local - (sum_x * sum_y) / n) / denom
    return _replace_invalid(slope)


def F_alpha158_beta(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    close = _replace_invalid(quot_df["close"].astype(float))
    slope = _rolling_slope(close, int(period))
    signal = _safe_divide(slope, close)
    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_beta": {
        "function": F_alpha158_beta,
        "alpha158_name": "BETA",
        "category": "trend",
        "formula": "Slope(close,N)/close",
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
