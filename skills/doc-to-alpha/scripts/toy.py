"""Toy market and operators adapted from QuantSkills / abgyjaguo, 2026-12-18."""
from typing import Any

import numpy as np
import pandas as pd


def make_toy_data(
    num_dates: int = 30,
    num_symbols: int = 5,
    seed: int = 42,
) -> pd.DataFrame:
    """Create synthetic OHLCV data suitable for alpha expression validation.

    Generates realistic prices following random walks with proper
    OHLC relationships (high ≥ max(open, close), low ≤ min(open, close)).

    Args:
        num_dates: Number of trading days (default 30).
        num_symbols: Number of synthetic stocks (default 5).
        seed: Random seed for reproducibility (default 42).

    Returns:
        DataFrame with columns: ``date``, ``symbol``, ``open``, ``high``,
        ``low``, ``close``, ``volume``, ``amount``.
    """
    rng = np.random.default_rng(seed)
    symbols = [f"TEST{i:03d}" for i in range(num_symbols)]
    dates = pd.date_range("2024-01-01", periods=num_dates, freq="B")

    rows: list[dict[str, Any]] = []
    for sym in symbols:
        drift = rng.normal(0.0002, 0.0005)
        base_price = rng.uniform(10, 100)
        close_prices: list[float] = []
        for _ in range(num_dates):
            ret = rng.normal(drift, 0.02)
            base_price *= (1 + ret)
            close_prices.append(base_price)

        for d_idx, date in enumerate(dates):
            c = close_prices[d_idx]
            daily_range = c * rng.uniform(0.01, 0.04)
            o = c * rng.uniform(0.98, 1.02)
            h = max(o, c) + daily_range * rng.uniform(0, 0.5)
            l = min(o, c) - daily_range * rng.uniform(0, 0.5)
            v = rng.integers(100_000, 10_000_000)
            rows.append({
                "date": date.strftime("%Y%m%d"),
                "symbol": sym,
                "open": round(o, 2),
                "high": round(h, 2),
                "low": round(l, 2),
                "close": round(c, 2),
                "volume": float(v),
                "amount": round(c * v, 2),
            })

    return pd.DataFrame(rows)


class ToyAlphaEngine:
    """Local matrix operators for synthetic validation."""

    def __init__(self, df: pd.DataFrame) -> None:
        df = df.copy()
        df["date"] = df["date"].astype(str)
        df = df.sort_values(["date", "symbol"])
        self.matrices: dict[str, pd.DataFrame] = {}
        for col in ["open", "high", "low", "close", "volume", "amount"]:
            if col in df.columns:
                self.matrices[col] = df.pivot(
                    index="date", columns="symbol", values=col
                ).astype(float)
        if not self.matrices:
            raise ValueError("Toy data has no OHLCV fields.")
        self._template: pd.DataFrame = next(iter(self.matrices.values()))

    # ── internal utilities ────────────────────────────────────────────────

    def _ref(self, name: str) -> pd.DataFrame:
        if name not in self.matrices:
            available = ", ".join(self.matrices.keys())
            raise KeyError(
                f"Field '{name}' not in market data. Available: {available}"
            )
        return self.matrices[name]

    def _to_df(self, x: Any) -> pd.DataFrame:
        if isinstance(x, pd.DataFrame):
            return x
        ref = self._template
        if isinstance(x, (int, float, np.integer, np.floating)):
            return pd.DataFrame(float(x), index=ref.index, columns=ref.columns)
        if isinstance(x, pd.Series):
            return pd.DataFrame(
                [x.values] * len(ref), index=ref.index, columns=ref.columns
            )
        raise TypeError(f"Cannot coerce {type(x).__name__} to DataFrame")

    # ── cross-sectional ───────────────────────────────────────────────────

    def rank(self, x: Any) -> pd.DataFrame:
        return self._to_df(x).rank(axis=1, pct=True)

    def zscore(self, x: Any) -> pd.DataFrame:
        x = self._to_df(x)
        row_std = x.std(axis=1).replace(0, np.nan)
        return x.sub(x.mean(axis=1), axis=0).div(row_std, axis=0)

    def scale(self, x: Any, a: float = 1.0) -> pd.DataFrame:
        x = self._to_df(x)
        row_sum = x.abs().sum(axis=1).replace(0, np.nan)
        return x.div(row_sum, axis=0) * a

    # ── time-series ───────────────────────────────────────────────────────

    def delay(self, x: Any, n: int) -> pd.DataFrame:
        return self._to_df(x).shift(n)

    def delta(self, x: Any, n: int) -> pd.DataFrame:
        x = self._to_df(x)
        return x - x.shift(n)

    def returns(self, x: Any = None, n: int = 1) -> pd.DataFrame:
        base = self._to_df(x) if x is not None else self._ref("close")
        return base.pct_change(n, fill_method=None)

    def adv(self, n: int) -> pd.DataFrame:
        return self.ts_mean(self._ref("volume"), n)

    def ts_mean(self, x: Any, n: int) -> pd.DataFrame:
        return self._to_df(x).rolling(n, min_periods=1).mean()

    def ts_std(self, x: Any, n: int) -> pd.DataFrame:
        return self._to_df(x).rolling(n, min_periods=2).std()

    def ts_max(self, x: Any, n: int) -> pd.DataFrame:
        return self._to_df(x).rolling(n, min_periods=1).max()

    def ts_min(self, x: Any, n: int) -> pd.DataFrame:
        return self._to_df(x).rolling(n, min_periods=1).min()

    def ts_sum(self, x: Any, n: int) -> pd.DataFrame:
        return self._to_df(x).rolling(n, min_periods=1).sum()

    def ts_rank(self, x: Any, n: int) -> pd.DataFrame:
        def _rank_last(w: np.ndarray) -> float:
            s = pd.Series(w)
            return float(s.rank(pct=True).iloc[-1])

        return self._to_df(x).apply(
            lambda col: col.rolling(n, min_periods=max(1, n // 2)).apply(
                _rank_last, raw=False
            )
        )

    def ts_zscore(self, x: Any, n: int) -> pd.DataFrame:
        x = self._to_df(x)
        rm = x.rolling(n, min_periods=1).mean()
        rs = x.rolling(n, min_periods=2).std().replace(0, np.nan)
        return (x - rm) / rs

    def ts_argmax(self, x: Any, n: int) -> pd.DataFrame:
        return self._to_df(x).apply(
            lambda col: col.rolling(n, min_periods=1).apply(
                lambda w: float(len(w) - 1 - int(np.argmax(w))), raw=True
            )
        )

    def ts_argmin(self, x: Any, n: int) -> pd.DataFrame:
        return self._to_df(x).apply(
            lambda col: col.rolling(n, min_periods=1).apply(
                lambda w: float(len(w) - 1 - int(np.argmin(w))), raw=True
            )
        )

    def decay_linear(self, x: Any, n: int) -> pd.DataFrame:
        weights = np.arange(1, n + 1, dtype=float)
        weights /= weights.sum()
        return self._to_df(x).apply(
            lambda col: col.rolling(n, min_periods=n).apply(
                lambda w: float(np.dot(w, weights)), raw=True
            )
        )

    # ── pairwise ──────────────────────────────────────────────────────────

    def correlation(self, x: Any, y: Any, n: int) -> pd.DataFrame:
        x, y = self._to_df(x), self._to_df(y)
        result = pd.DataFrame(np.nan, index=x.index, columns=x.columns)
        for sym in x.columns:
            if sym in y.columns:
                result[sym] = x[sym].rolling(n, min_periods=2).corr(y[sym])
        return result

    def covariance(self, x: Any, y: Any, n: int) -> pd.DataFrame:
        x, y = self._to_df(x), self._to_df(y)
        result = pd.DataFrame(np.nan, index=x.index, columns=x.columns)
        for sym in x.columns:
            if sym in y.columns:
                result[sym] = x[sym].rolling(n, min_periods=2).cov(y[sym])
        return result

    # ── element-wise ──────────────────────────────────────────────────────

    def sign(self, x: Any) -> pd.DataFrame:
        return pd.DataFrame(
            np.sign(self._to_df(x)),
            index=self._template.index,
            columns=self._template.columns,
        )

    def log(self, x: Any) -> pd.DataFrame:
        return np.log(self._to_df(x))

    def abs(self, x: Any) -> pd.DataFrame:
        return self._to_df(x).abs()

    def power(self, x: Any, n: Any) -> pd.DataFrame:
        return self._to_df(x) ** n

    def signed_power(self, x: Any, n: Any) -> pd.DataFrame:
        x = self._to_df(x)
        return np.sign(x) * (x.abs() ** n)

    def _min(self, x: Any, y: Any) -> pd.DataFrame:
        return self._to_df(x).combine(self._to_df(y), np.minimum)

    def _max(self, x: Any, y: Any) -> pd.DataFrame:
        return self._to_df(x).combine(self._to_df(y), np.maximum)

    def clip(self, x: Any, lower: Any, upper: Any) -> pd.DataFrame:
        x = self._to_df(x)
        lv = (
            self._to_df(lower)
            if isinstance(lower, (pd.DataFrame, pd.Series))
            else lower
        )
        uv = (
            self._to_df(upper)
            if isinstance(upper, (pd.DataFrame, pd.Series))
            else upper
        )
        return self._min(self._max(x, lv), uv)
