---
name: alpha-factor-library
description: Compute Alpha101, Alpha158 and Alpha191 values from daily market CSV files, with a per-factor coverage report. Use for classic factor replication and feature extraction.
license: GPL-3.0-only
---

# Alpha Factor Library

Read [input schema](references/input_schema.md) for column requirements. Run commands from this skill directory. Use a fresh absolute output path outside the installation.

- Preserve symbol strings, one market per run and one row per date and symbol. Ask about price adjustments or missing fields if they affect the desired factors. Date filters apply before rolling calculations, so include warm-up history.
- Create a config from [the sample](examples/compute_input.json). Replace the sample symbols or remove that filter. Prefer set-qualified IDs, including `alpha158:alpha158.ma.p5`. Set `n_jobs` to 1 for small runs. Select all only when requested.
- Run `python scripts/compute_alpha_factors.py --input CONFIG.json --output DIRECTORY`. Use the bundled synthetic CSV for demonstrations only.
- Report requested, exported, finite and skipped counts separately from `alpha_compute_summary.json`. Check `skipped_factors.json` and missing values before interpreting individual series. Disclose approximated turnover, date range, symbol count and any sparse results. A single finite value counts toward coverage. Explain which missing results need additional inputs and which lack an implementation.
- Return paths to the wide CSVs. Keep the library prefix when joining on date and symbol. Never infer predictive power or place trades from these values.

[Formula origins](references/source_boundary.md) · [QuantSkills source](https://github.com/quantskills/skill-factor-alpha191-alpha101/tree/c92ee90d8855899cc33c8b6d76e1c209e5ca1c8e) · [License](LICENSE). TQX local adaptation, 2026-12-18.
