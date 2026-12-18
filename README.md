# TQX Quant Skills

**Give your coding agent a quant research toolkit.** Calculate classic factors from a stock CSV, explore why a winning backtest can fall apart, or check an AI-generated formula before you backtest it.

[Try the Python demo](#quick-start) · [Set up your agent](#agent-setup) · [Explore the skills](#explore-the-skills)

![Results on synthetic data. With a benchmark, 429 of 450 factors returned values. The winning window's net Sharpe fell from 1.28 to −1.28 on unseen data. Two example formulas passed local checks and two were rejected.](examples/results.png)

**Try all three locally.** After installing dependencies, the Python examples run offline with synthetic data. No TQX account, market feed or model key is required. To generate new ideas from a note, use your own coding agent.

## Explore the skills

### [Alpha Factor Library](skills/alpha-factor-library/)

**Which factors can I compute from daily prices and volume?** Export Alpha101, Alpha158 and Alpha191 features as CSVs and inspect missing results. Of 450 definitions, 426 produced a value on the sample panel. Adding a benchmark enabled three more.

[Compare coverage](examples/coverage.md) · [See the 21 missing implementations](examples/unimplemented.json)

### [Backtest Bias Lab](skills/backtest-bias-audit/)

**Would you trust the winner of 25 backtests?** In one simulation, the winning 70-day momentum window went from a net Sharpe of **1.28** in training to **−1.28** on unseen data. Reproduce the experiment, change costs and spot the effect of trading on information you didn't have yet. The lab runs a built-in strategy only.

[Read the illustrated report](examples/audit/report.md) · [Inspect all 25 windows](examples/audit/windows.csv)

### [Doc to Alpha](skills/doc-to-alpha/)

**Can I catch a bad formula before a backtest?** Give your agent a research note or bring an existing expression. Python checks allowed operations, numerical output and whether earlier results change when later data is removed. Review the economic meaning separately.

[Read the note](skills/doc-to-alpha/examples/note.txt) · [See what passed](examples/validated.json) · [See what failed and why](examples/rejected.json)

## Quick start

Use Python 3.12 on macOS or Linux. From a terminal, download the repository and run the examples. If you already have a checkout, start at the virtual environment step in its root.

```bash
git clone https://github.com/tqx-ai/quant-skills.git
cd quant-skills
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python demo.py
```

The quick run uses four factors and four prepared expressions. Expect these lines followed by the path to a new results folder.

```text
compute_input: 4 factors with finite values, 0 skipped
Selected 70 days. Train 1.28, holdout -1.28
ideas: 2 accepted, 0 rejected
rejected: 0 accepted, 2 rejected
```

Open `audit/report.md` in that folder for the chart. The two rejections are intentional. See `rejected.json` for correction hints.

Run `python demo.py --full` to request all 450 definitions on US-style and HK-style synthetic panels, repeat the US-style run with a benchmark, and simulate 200 independent paths under a null model. The first chart may take a moment while Matplotlib builds its font cache.

## Agent setup

**Try one without installing it.** Open this checkout in a coding agent that can read files and run Python. Set up the virtual environment above, then paste a request like this one.

> Read `skills/backtest-bias-audit/SKILL.md`. Use the Python interpreter in this checkout's .venv. Run the built-in experiment and show me the chart. Explain what changed when the signal was delayed by one day.

**Install for this project.** From the checkout root, choose the destination for [Codex](https://developers.openai.com/codex/skills/) or [Claude Code](https://code.claude.com/docs/en/skills). Use a clean checkout. The example copies each complete skill folder and skips existing copies.

```bash
dest=.agents/skills
# For Claude Code, replace the line above with dest=.claude/skills
mkdir -p "$dest"
for skill in alpha-factor-library backtest-bias-audit doc-to-alpha; do
  if [ ! -e "$dest/$skill" ] && [ ! -L "$dest/$skill" ]; then
    cp -R "skills/$skill" "$dest/"
  fi
done
```

Start a new session in the checkout. Use `$alpha-factor-library` in Codex or `/alpha-factor-library` in Claude Code. Point the agent at the checkout's `.venv/bin/python` if it uses a different environment. To update an installed copy, compare it with the source before replacing local changes. Each folder also has its own `requirements.txt` for standalone use.

| Try asking your agent | What to inspect |
| --- | --- |
| Calculate the four sample factors. Why are the first four MA5 values empty? | [Input and output example](skills/alpha-factor-library/) |
| Compare the baseline with a 10 bps linear fee. Did the winning window change? | [Fixed window vs. rerun](skills/backtest-bias-audit/) |
| Draft a five-day momentum factor from the sample note. Check it, then show me what happens if the sign flips. | [What the checker can miss](skills/doc-to-alpha/) |

Only share research notes with an agent authorized to process them. The Python checker works locally. Your agent may use a remote model.

## Bring your own research

- **Daily prices** — [Map your CSV columns](skills/alpha-factor-library/references/input_schema.md) and review adjustments, warm-up history and symbol filters.
- **Research notes** — [Check supported fields and operators](skills/doc-to-alpha/references/alpha_ops.md) before drafting expressions.
- **Optional TQX integration** — [Prepare a daily export or compare Qube behavior](integrations/README.md). The three examples run independently of TQX services.

The examples demonstrate reproducibility on synthetic data. They do not establish predictive power, validate every formula or certify a trading strategy. No orders are placed.

If you use these examples in your research, **star the repository** to find them again. Contributions with small reproducible cases are welcome.

[Contributing](CONTRIBUTING.md) · [QuantSkills credits and TQX changes](SOURCES.md) · [GPL-3.0-only](LICENSE)
