# Upstream sources and changes

This local TQX edition adapts QuantSkills community projects under [GPL-3.0-only](LICENSE). The three links pin the exact snapshots. Credits belong to the original project contributors. The Git author in parentheses identifies the pinned commit only.

| Skill | QuantSkills source | Changes on 2026-12-18 |
| --- | --- | --- |
| Alpha Factor Library | [c92ee90 · skill-factor-alpha191-alpha101](https://github.com/quantskills/skill-factor-alpha191-alpha101/tree/c92ee90d8855899cc33c8b6d76e1c209e5ca1c8e) (X-Tech-group) | Reused formula modules. Adapted data checks, single-worker selection, coverage, skip diagnostics and CLI. Replaced fixtures and agent instructions. |
| Backtest Bias Lab | [affafd2 · skill-backtesting-bias-avoidance](https://github.com/quantskills/skill-backtesting-bias-avoidance/tree/affafd2537671e5df6a9a44a137d82a9c95504bf) (shadowKen0710) | Extracted the synthetic experiment, statistics and costs. New chart, English reports and independent null simulation. Omitted live downloads. |
| Doc to Alpha | [b79bb29 · skill-doc-to-alphas](https://github.com/quantskills/skill-doc-to-alphas/tree/b79bb29c051dc504fe5d0b01c1d65af90c20f4ef) (abgyjaguo) | Adapted the toy market, operators and reference. Replaced Python expression evaluation with a restricted interpreter. Added document excerpts, compatibility notes, examples and tests. |

See the [formula provenance](skills/alpha-factor-library/references/source_boundary.md). All price panels, signals and portfolio charts shipped here are synthetic. No API response or third-party market history is bundled. Upstream verification labels do not carry over. This software comes without warranty.
