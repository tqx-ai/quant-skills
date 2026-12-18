"""Generate a deterministic panel of fictional securities in two symbol formats."""
from pathlib import Path

import numpy as np
import pandas as pd


def panel():
    rng = np.random.default_rng(173)
    dates = pd.bdate_range("2023-01-02", periods=280)
    rows = []
    for symbol in ("TESTA.US", "TESTB.US", "TESTC.US", "TESTD.US", "TESTE.US", "TESTF.US",
                   "09001.HK", "09002.HK", "09003.HK", "09004.HK", "09005.HK", "09006.HK"):
        close = rng.uniform(15, 100)
        for date in dates:
            opening = close * np.exp(rng.normal(0, .004))
            close = opening * np.exp(rng.normal(.00015, .014))
            high = max(opening, close) * (1 + rng.uniform(.001, .02))
            low = min(opening, close) * (1 - rng.uniform(.001, .02))
            volume = rng.integers(50000, 2000000)
            vwap = (opening + high + low + 2 * close) / 5
            rows.append([date.strftime("%Y%m%d"), symbol, opening, high, low, close,
                         volume, vwap * volume, vwap])
    return pd.DataFrame(rows, columns="date symbol open high low close volume amount vwap".split())


if __name__ == "__main__":
    df = panel()
    us = df[df.symbol.str.endswith(".US")]
    baseline = us.groupby("date")[["open", "close"]].mean()
    baseline.to_csv(Path(__file__).with_name("benchmark.csv"), float_format="%.6f")
    df.to_csv(Path(__file__).with_name("synthetic.csv"), index=False, float_format="%.6f")
