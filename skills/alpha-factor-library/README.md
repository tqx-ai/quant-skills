# Alpha Factor Library

**Turn a daily stock CSV into a factor matrix.** Pick individual features or ask for all 450 definitions across Alpha101, Alpha158 and Alpha191. You get a CSV for each family and a report explaining gaps.

![Alpha158 five-day mean close divided by the latest close, for six fictional stocks over twelve dates.](examples/ma5.png)

## What can I calculate?

We ran six fictional stocks over 280 weekdays. Each count below requires at least one finite value. A column can still contain gaps. This measures execution coverage. Formula accuracy and predictive power need separate tests.

| Family | Definitions | Stock panel | With benchmark |
| --- | ---: | ---: | ---: |
| Alpha101 | 101 | 82 | 82 |
| Alpha158 | 158 | 158 | 158 |
| Alpha191 | 191 | 186 | 189 |
| **Total** | **450** | **426** | **429** |

The synthetic benchmark unlocks Alpha191 075, 181 and 182. The other [21 definitions](../../examples/unimplemented.json) require implementation work, even with additional data. [Compare both market-style panels](../../examples/coverage.md).

## Try four factors

**Ask your agent** after [setup](../../README.md#agent-setup)

> Use Alpha Factor Library on the bundled CSV. Compute the four sample factors. Show me the first valid MA5 value for TESTA.US, explain the missing dates and list anything skipped.

**Or run Python** from this skill folder with Python 3.12 in an active virtual environment. Use a fresh output path each time.

```bash
python -m pip install -r requirements.txt
python scripts/compute_alpha_factors.py --input examples/compute_input.json --output outputs/quick
```

The [configuration](examples/compute_input.json) selects two Alpha101 features, one Alpha158 feature and one Alpha191 feature. All four return values on [this CSV](examples/synthetic.csv). Compare the input close with the first rows for TESTA.US in `outputs/quick/alpha158_values.csv`.

| Date | Close | alpha158.ma.p5 |
| --- | ---: | ---: |
| 2023-01-02 | 20.868930 | — |
| 2023-01-03 | 21.232949 | — |
| 2023-01-04 | 21.140384 | — |
| 2023-01-05 | 21.493328 | — |
| 2023-01-06 | 20.949252 | 1.00896054 |

Here MA5 is the mean of five closes divided by the current close. The first four dates lack enough history. A value above one means the current close is below the five-day mean.

## Use your own data

Save the following as `my-run.json` beside `daily.csv`. Include one row per date and symbol with `date, symbol, open, high, low, close, volume`. This example computes a single feature for every symbol.

```json
{
  "market_data_csv_path": "daily.csv",
  "alpha_names": ["alpha158:alpha158.ma.p5"],
  "n_jobs": 1
}
```

```bash
python scripts/compute_alpha_factors.py --input my-run.json --output outputs/my-run
```

- Keep one market per run. When adapting the sample config, replace or remove the fictional `symbols` filter. Qualify factor IDs to avoid name collisions.
- Include warm-up history. Filtering occurs before rolling calculations. Check units, splits, dividends, suspensions and point-in-time universe membership.
- Omit `adjfactor` for raw prices. If provided, the engine divides supplied prices by it. Without `amount`, traded value is estimated from close × volume. See [all fields](references/input_schema.md).

## Inspect the results

Read `alpha_compute_summary.json` for requested, returned, finite and all-missing counts. Check `skipped_factors.json` for missing benchmark data and unavailable implementations. Other engine failures may surface as missing results. Join the family CSVs on date and symbol, keeping family prefixes to distinguish duplicate IDs. Keep `run_config.json` private if paths or data are sensitive.

<details>
<summary>Reproduce the full coverage table</summary>

```bash
python scripts/compute_alpha_factors.py --input examples/all-us.json --output outputs/us
python scripts/compute_alpha_factors.py --input examples/all-hk.json --output outputs/hk
python scripts/compute_alpha_factors.py --input examples/us-with-benchmark.json --output outputs/with-benchmark
```

The [sample generator](examples/make_sample.py) uses weekdays and fictional symbols. The dates do not follow exchange holiday calendars.

</details>

[Agent instructions](SKILL.md) · [Formula sources](references/source_boundary.md) · [All skills](../../README.md)
