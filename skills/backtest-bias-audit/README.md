# Backtest Bias Lab

**Would you trust the winner of 25 backtests?** On one simulated price path, a 70-day momentum rule won with a net Sharpe of **1.28** in training. On the next 450 days, its net Sharpe fell to **−1.28**.

![Training vs. holdout Sharpe for 25 momentum windows and wealth before and after costs. The orange point marks the training winner.](../../examples/audit/audit.png)

[Read the report](../../examples/audit/report.md) · [Compare all windows](../../examples/audit/windows.csv) · [Inspect the numbers](../../examples/audit/audit.json)

This is a controlled experiment with a built-in strategy. You can change the simulation and costs. The lab cannot import or certify your own strategy, fills or returns.

## Three ways a result can change

| Question | Comparison | Annualized Sharpe |
| --- | --- | ---: |
| Did we trade too early? | Same-bar vs. prior-bar signal, before costs | **1.62 → 0.55** |
| What did turnover cost? | Prior-bar signal, before vs. after costs | **0.55 → 0.42** |
| Did the winner hold up? | Training vs. untouched holdout, after costs | **1.28 → −1.28** |

The first two rows cover the same 1,500 days with the 70-day window held fixed. The deliberately leaky version credits the signal with the price move that created it. Delaying exposure by one bar removes that advantage. The last row compares two time periods. One reversal alone cannot establish its cause.

## Run the experiment

**Ask your agent** after [setup](../../README.md#agent-setup). The skill ID remains `backtest-bias-audit`.

> Use Backtest Bias Lab. Run the baseline, then raise the linear fee to 10 bps while keeping impact at 5 bps. Show the chart, compare winners and separate the timing effect from the fee effect.

**Or run Python** from this skill folder with Python 3.12 in an active virtual environment. Use a fresh output folder for each scenario.

```bash
python -m pip install -r requirements.txt
python scripts/run_backtest.py --out outputs/baseline
python scripts/run_backtest.py --out outputs/stress --cost-bps 10 --impact-bps 5
```

Open `report.md` and `audit.png` in each output folder. Compare `windows.csv` for every trial and `audit.json` for the selected window and settings.

| Linear fee | Training winner | Full-period net Sharpe | Holdout net Sharpe |
| --- | ---: | ---: | ---: |
| 5 bps | 70 days | 0.42 | −1.28 |
| 10 bps | 70 days | 0.37 | −1.36 |

The winner stays the same here. Rerunning selection at another fee **can** change the winner. The sensitivity table inside a single report keeps the lookback fixed.

## Change the path

```bash
python scripts/run_backtest.py --seed 42 --out outputs/alternate
python scripts/run_backtest.py --mc-paths 200 --out outputs/full
```

- **Selection.** The baseline uses seed 7. Test the sign of trailing returns from 5 to 125 days in steps of 5. Choose the highest net Sharpe on the first 1,050 days and evaluate on the last 450. Keep the holdout out of subsequent tuning.
- **Costs.** Charge a linear fee on turnover plus an impact coefficient times turnover raised to 1.5. Baseline coefficients are 5 bps each. Sharpe assumes a zero risk-free rate and 252 periods a year.
- **Diagnostics.** Read the full-history probability of backtest overfitting and deflated Sharpe separately from the holdout. The splits overlap and lookbacks are correlated.
- **Null simulation.** The optional 200 paths use zero log-return autocorrelation. The legacy field `null_simulation.fdr` measures how often the approximate holdout Sharpe interval lies above zero. It does not estimate a portfolio-level false discovery rate.

[Agent instructions](SKILL.md) · [All skills](../../README.md)
