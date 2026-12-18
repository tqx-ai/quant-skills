# TQX data and research

## Start with a daily export

From the repository root, supply one market per CSV. Required fields are date, symbol, open, high, low, close and volume. Optional fields are amount and vwap. Prepare raw prices before import. This adapter drops other fields and preserves symbol text.

```bash
python integrations/tqx_daily.py --csv daily.csv --out outputs/imported
python skills/alpha-factor-library/scripts/compute_alpha_factors.py --input outputs/imported/config.json --output outputs/factors
```

## Optional live data

Only `--fetch` requests data. It requires the separate [local tqx-data package](https://github.com/tqx-ai/tqx-docs/blob/main/data/local-package.mdx), a configured `TQX_API_KEY` and appropriate entitlements. Keep credentials outside the repository. Example requests, subject to coverage and symbol conventions:

```bash
python integrations/tqx_daily.py --fetch us --symbols AAPL.US MSFT.US --start 20250101 --end 20250331 --out outputs/us-import
python integrations/tqx_daily.py --fetch hk --symbols 0700.HK 0005.HK --start 20250101 --end 20250331 --out outputs/hk-import
```

Local tests cover the CSV path and simulated method dispatch. Authenticated downloads have not been tested. Check dates, returned symbols, price adjustments, turnover units and history before computing factors. Supply a broader point-in-time universe for cross-sectional work.

## Before moving a formula to Qube

Compare the [platform operators](https://github.com/tqx-ai/tqx-ts/blob/main/skills/tqx-research/references/factor-operators.md) on identical dates and symbols. Qube RANK and DELAY can fill missing outputs with zero. RETURNS can divide by zero during warm-up. TS_RANK requires a full window. Check field availability for each market. No script creates or executes Qube resources.
