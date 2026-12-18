import numpy as np
import pandas as pd


def _clean_series(series: pd.Series) -> pd.Series:
    series = pd.to_numeric(series, errors="coerce")
    return series.replace([np.inf, -np.inf], np.nan)


def _safe_divide(numerator, denominator):
    numerator = _clean_series(pd.Series(numerator)) if not isinstance(numerator, pd.Series) else _clean_series(numerator)
    denominator = _clean_series(pd.Series(denominator)) if not isinstance(denominator, pd.Series) else _clean_series(denominator)
    result = numerator / denominator
    result = result.where(denominator != 0)
    return result.replace([np.inf, -np.inf], np.nan)


def F_alpha158_corr(quot_df: pd.DataFrame, period: int = 60) -> pd.DataFrame:
    if period <= 0:
        raise ValueError("period must be a positive integer")

    close = _clean_series(quot_df["close"])
    volume = _clean_series(quot_df["volume"])

    log_volume = np.log((volume + 1).where((volume + 1) > 0))
    log_volume = _clean_series(log_volume)

    xy = close * log_volume

    mean_x = close.rolling(window=period, min_periods=period).mean()
    mean_y = log_volume.rolling(window=period, min_periods=period).mean()
    mean_xy = xy.rolling(window=period, min_periods=period).mean()

    mean_x2 = (close * close).rolling(window=period, min_periods=period).mean()
    mean_y2 = (log_volume * log_volume).rolling(window=period, min_periods=period).mean()

    cov_xy = mean_xy - mean_x * mean_y
    var_x = mean_x2 - mean_x * mean_x
    var_y = mean_y2 - mean_y * mean_y

    denom = np.sqrt(var_x * var_y)
    signal = _safe_divide(cov_xy, denom)
    signal = _clean_series(signal)

    return pd.DataFrame({"signal": signal}, index=quot_df.index)


FACTOR_SPECS = {
    "F_alpha158_corr": {
        "function": F_alpha158_corr,
        "alpha158_name": "CORR",
        "category": "volume_price",
        "formula": "Corr(close,Log(volume+1),N)",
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
