# Would you trust the best of 25 backtests?

The **70-day** window won on the first 1,050 simulated days.
Its annualized net Sharpe went from **1.28** in training to **-1.28**
over the last 450 days. Only training returns determined the winner.

![All candidates and the selected equity curve](audit.png)

## Where the result changes

| Full history, selected window | Annualized Sharpe |
| --- | ---: |
| Same-bar signal, before costs (deliberate look-ahead) | 1.62 |
| Prior-bar signal, before costs | 0.55 |
| Prior-bar signal, after costs | 0.42 |

The first row gives a signal credit for the move that produced it.
Compare the last two rows to isolate costs. The synthetic model charges
5 bps per unit of turnover plus 5 bps times turnover to the power 1.5.

## Sensitivity to linear costs

Full-history net Sharpe with impact held fixed, using the same window.

| Linear fee | Sharpe |
| --- | ---: |
| 0 bps | 0.48 |
| 5 bps | 0.42 |
| 10 bps | 0.37 |
| 20 bps | 0.27 |
| 40 bps | 0.06 |

## Selection diagnostics

- **PBO 79.4%**. Across 252 overlapping symmetric splits of ten blocks,
  this fraction of in-split winners ranked at or below the median on the complementary blocks.
- **Deflated Sharpe ratio 46.2%**. Full-history statistic using 25 trials.
  These windows are correlated. This statistic is sensitive to the assumed number of trials.
- The holdout HAC t-statistic is -1.57. See [all windows](windows.csv)
  and [run details](audit.json). Reusing this holdout to choose another winner contaminates it.

## Independent null simulation

On 200 independent zero-autocorrelation paths, 3.5% of selected windows
had a positive lower bound for the approximate holdout Sharpe interval.
This is a simulation frequency under this null model.

## Scope

One synthetic price path (seed 7, log-return AR coefficient 0.05), 252 periods per year,
zero risk-free rate. Positions are the sign of trailing returns. Exposure is lagged
one bar and costs are booked at rebalance. No borrow, fills or liquidity constraints.
This experiment cannot certify an external strategy or establish future performance.
