# How many of the 450 factors actually return values?

Synthetic data only. Each market-style panel contains 280 weekdays and six fictional symbols. A factor counts once it has at least one finite output on the panel. This test measures execution coverage. It does not assess accuracy or predictive power.

| Fixture | Alpha101 | Alpha158 | Alpha191 | Finite | Skipped |
| --- | ---: | ---: | ---: | ---: | ---: |
| US-style symbols | 82 | 158 | 186 | 426 | 24 |
| HK-style symbols | 82 | 158 | 186 | 426 | 24 |
| US-style with synthetic benchmark | 82 | 158 | 189 | 429 | 21 |

The benchmark uses the daily average open and close across the six fictional US-style symbols. It enables Alpha191 IDs 075, 181 and 182. No returned column was entirely missing. See [summary](coverage.json).

## Why 21 remain unavailable

The pinned engine leaves 18 industry-neutralization formulas and one market-cap formula in Alpha101 unimplemented. Alpha191 also skips the Fama–French regression (030) and filtered benchmark regression (149). These [21 IDs](unimplemented.json) require implementation work even if the data is supplied.

[Run the three panels](../skills/alpha-factor-library/README.md) or use the full demo from the repository root.
