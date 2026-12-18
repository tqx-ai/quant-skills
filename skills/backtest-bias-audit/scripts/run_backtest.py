"""Run the offline momentum experiment and export reproducible diagnostics."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from engine import (LOOKBACKS, _synthetic_prices, compute_path, metrics, monte_carlo,
                    run_clean, run_leaky)


def chart(result, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 3.8), layout="constrained")
    navy, teal, orange = "#162e47", "#087e75", "#bd4b2e"
    for ax in (left, right):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, labelcolor=navy, pad=7)
        ax.grid(axis="y", color="#e5ebf0")
        ax.set_axisbelow(True)
    scan = np.asarray(result["scan"])
    x, y = scan[:, 1], scan[:, 2]
    left.axhline(0, color="#afbec9", lw=1)
    left.scatter(x, y, color="#769aaa", s=38)
    best = result["best"]
    left.scatter(*best[1:], color=orange, s=80, zorder=3)
    left.annotate(f"{best[0]} days", best[1:], xytext=(-10, 10),
                  textcoords="offset points", ha="right", color=orange)
    left.margins(x=.13, y=.18)
    left.set(xlabel="Training Sharpe", ylabel="Holdout Sharpe")
    left.set_title("25 momentum windows", loc="left", color=navy, weight="bold")
    for key, color, label in [("gross", navy, "Before costs"), ("net", teal, "After costs")]:
        right.plot((1 + result[key]).cumprod().to_numpy(), color=color, lw=1.4, label=label)
    right.axvline(result["split"], color=orange, ls="--", label="Holdout begins")
    right.legend(frameon=False, fontsize=9)
    right.set(xlabel="Simulated trading day", ylabel="Wealth from one unit")
    right.set_title("Selected window on synthetic prices", loc="left", color=navy, weight="bold")
    fig.savefig(path, dpi=160)
    plt.close(fig)


def run(out, cost_bps=5, impact_bps=5, mc_paths=0, seed=7):
    if not all(math.isfinite(v) and 0 <= v <= 1000 for v in (cost_bps, impact_bps)):
        raise ValueError("Cost and impact must each be between 0 and 1,000 bps.")
    if mc_paths < 0:
        raise ValueError("Use a nonnegative path count.")
    prices = _synthetic_prices(seed=seed)
    cost, impact = cost_bps / 10000, impact_bps / 10000
    p = compute_path(prices, cost, impact, len(LOOKBACKS))
    window, train, test = p["best"]
    sensitivity = {str(bp): metrics(run_clean(prices, p["pos"], bp/10000, impact)[1])["sharpe"]
                   for bp in (0, 5, 10, 20, 40)}
    stats = dict(source="synthetic", seed=seed, days=len(prices), split=p["split"],
                 trials=len(LOOKBACKS), window=window, train_net=train, holdout_net=test,
                 same_bar_gross=metrics(run_leaky(prices, p["pos"]))["sharpe"],
                 lagged_gross=metrics(p["gross"])["sharpe"], lagged_net=metrics(p["net"])["sharpe"],
                 cost_bps=cost_bps, impact_bps=impact_bps, sensitivity=sensitivity,
                 pbo=p["pbo"], dsr=p["dsr"], holdout_hac=p["oos"])
    out.mkdir(exist_ok=True, parents=True)
    chart(p, out / "audit.png")
    pd.DataFrame(p["scan"], columns=["days", "train_net", "holdout_net"]).to_csv(
        out / "windows.csv", index=False)
    report = f"""# Would you trust the best of 25 backtests?

The **{window}-day** window won on the first 1,050 simulated days.
Its annualized net Sharpe went from **{train:.2f}** in training to **{test:.2f}**
over the last 450 days. Only training returns determined the winner.

![All candidates and the selected equity curve](audit.png)

## Where the result changes

| Full history, selected window | Annualized Sharpe |
| --- | ---: |
| Same-bar signal, before costs (deliberate look-ahead) | {stats['same_bar_gross']:.2f} |
| Prior-bar signal, before costs | {stats['lagged_gross']:.2f} |
| Prior-bar signal, after costs | {stats['lagged_net']:.2f} |

The first row gives a signal credit for the move that produced it.
Compare the last two rows to isolate costs. The synthetic model charges
{cost_bps:g} bps per unit of turnover plus {impact_bps:g} bps times turnover to the power 1.5.

## Sensitivity to linear costs

Full-history net Sharpe with impact held fixed, using the same window.

| Linear fee | Sharpe |
| --- | ---: |
"""
    report += "".join(f"| {bp} bps | {v:.2f} |\n" for bp, v in sensitivity.items())
    report += f"""
## Selection diagnostics

- **PBO {p['pbo']:.1%}**. Across 252 overlapping symmetric splits of ten blocks,
  this fraction of in-split winners ranked at or below the median on the complementary blocks.
- **Deflated Sharpe ratio {p['dsr']:.1%}**. Full-history statistic using 25 trials.
  These windows are correlated. This statistic is sensitive to the assumed number of trials.
- The holdout HAC t-statistic is {p['oos']['t']:.2f}. See [all windows](windows.csv)
  and [run details](audit.json). Reusing this holdout to choose another winner contaminates it.
"""
    if mc_paths:
        m = monte_carlo(mc_paths, cost, impact, len(LOOKBACKS), 0.0)
        stats["null_simulation"] = m
        report += f"""
## Independent null simulation

On {mc_paths} independent zero-autocorrelation paths, {m['fdr']:.1%} of selected windows
had a positive lower bound for the approximate holdout Sharpe interval.
This is a simulation frequency under this null model.
"""
    report += f"""
## Scope

One synthetic price path (seed {seed}, log-return AR coefficient 0.05), 252 periods per year,
zero risk-free rate. Positions are the sign of trailing returns. Exposure is lagged
one bar and costs are booked at rebalance. No borrow, fills or liquidity constraints.
This experiment cannot certify an external strategy or establish future performance.
"""
    (out / "audit.json").write_text(json.dumps(stats, indent=2, allow_nan=False)+"\n")
    (out / "report.md").write_text(report)
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("outputs/audit"))
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--cost-bps", type=float, default=5)
    parser.add_argument("--impact-bps", type=float, default=5)
    parser.add_argument("--mc-paths", type=int, default=0, help="Extra independent null paths")
    args = parser.parse_args()
    run(**vars(args))
    print(args.out / "report.md")
