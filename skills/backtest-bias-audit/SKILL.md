---
name: backtest-bias-audit
description: Demonstrate look-ahead, turnover costs and selection bias with 25 momentum windows on simulated prices. Use for a reproducible backtest audit lesson or sensitivity experiment.
license: GPL-3.0-only
---

# Backtest Bias Lab

This skill runs a built-in momentum experiment. If asked about an external strategy, explain that its signals, fills and trial history are outside this experiment. Never attribute synthetic results to a user portfolio.

Run `python scripts/run_backtest.py --out DIRECTORY` from this skill folder with a fresh absolute output directory. Defaults use seed 7 and 5 bps each for linear cost and impact. Use `--cost-bps`, `--impact-bps` or `--seed` for explicit scenarios. Add `--mc-paths 200` for the slower independent null simulation.

Read report.md, windows.csv and audit.json. Explain separately:
- Same-bar leakage versus lagged gross results on the full history.
- The effect of linear cost and impact at a fixed lookback.
- Training selection versus the final 30% holdout, both net.
- Overlap between the 252 splits and correlation across trials when interpreting PBO and DSR.

Link the chart and report. Preserve seed and settings. Do not tune on the holdout or treat this demonstration as a trading recommendation.

Adapted from [QuantSkills](https://github.com/quantskills/skill-backtesting-bias-avoidance/tree/affafd2537671e5df6a9a44a137d82a9c95504bf). TQX local adaptation, 2026-12-18. See [license](LICENSE).
