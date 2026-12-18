# Doc to Alpha

**Turn a research note into a formula you can inspect.** Your coding agent drafts candidates. A local Python checker tests the expressions on synthetic data and explains failures. You can also check existing formulas without a model.

## From a sentence to a factor

> Look for short-term reversal after a price decline on unusual volume.

The [sample note](examples/note.txt) suggests ranking stocks by the size of their decline and by volume relative to recent history. Here is one [prepared candidate](examples/ideas.json).

```text
rank(-returns(close, 1)) * rank(volume / max(delay(adv(20), 1), 1))
```

The first term ranks larger declines higher. The second compares today's volume with the previous rolling average, using partial history at the start. The product favors a combination of both. It does not filter out every stock with a positive return. The signal uses information available after the close.

| Local check | Sample result |
| --- | --- |
| Source excerpt | Found verbatim |
| Fields and operations | Supported by the local interpreter |
| Finite values | 145 of 150 across 30 dates and 5 stocks |
| Recompute with the final 6 days removed | First 24 dates unchanged |
| Does the ranking capture the research idea? | Review required |

[Inspect the full results](../../examples/validated.json) · [See the six fields and 27 named operators](references/alpha_ops.md)

## What gets rejected?

| Expression | Why it fails |
| --- | --- |
| `rank(delay(close, -1))` | A negative lag would read a future price. |
| `close / (high - high)` | The denominator is always zero. |

[See the rejection report and correction hints](../../examples/rejected.json)

### A mistake the checker can miss

Take the note's second idea, **five-day momentum**. Both expressions below pass the numerical checks and can carry exactly the same excerpt.

| Candidate | Higher scores go to |
| --- | --- |
| `rank(returns(close, 5))` | Larger five-day gains |
| `rank(-returns(close, 5))` | Larger five-day declines |

The second reverses the intended direction. Check the sign, horizon and information available at decision time before using a candidate. A matching quote proves only that the text appears in the note.

## Try it with your agent

After [agent setup](../../README.md#agent-setup), paste this request.

> Use Doc to Alpha with the bundled note. Draft one reversal factor and one momentum factor. Quote the supporting text, run the local checks and explain which stocks each expression ranks highest. Flag any assumptions the checker cannot verify.

Only give a model text it is authorized to process. The scripts make no model calls. Your agent may send prompts to its provider.

## Reproduce the checks in Python

From this skill folder, use Python 3.12 in an active virtual environment. This run uses **prepared candidates** and requires no model key.

```bash
python -m pip install -r requirements.txt
python scripts/generate_alphas.py --alphas examples/ideas.json \
  --evidence examples/note.txt --output outputs/check.json
```

Expect `2 passed, 0 rejected`. Next, run the two deliberate failures.

```bash
python scripts/generate_alphas.py --alphas examples/rejected.json \
  --correction-context --output outputs/retry.json
```

Expect `0 passed, 2 rejected` and exit code **1**. Open the new `outputs/retry.json` for hints. If no new report was written, check the input and paths.

## Use a new note

Save a plain-text note as `my-note.txt`. This command **writes a prompt** for an agent.

```bash
python scripts/generate_alphas.py --document my-note.txt --output outputs/prompt.txt
```

Give the prompt to your agent. Save its response as `outputs/candidates.json` in the [example format](examples/ideas.json), then run the checker.

```bash
python scripts/generate_alphas.py --alphas outputs/candidates.json \
  --evidence my-note.txt --correction-context --output outputs/review.json
```

With `--evidence`, each idea needs a rationale and an exact excerpt. Review missing values and warm-up behavior on your own data. The optional `qube_review` notes highlight known differences and `unmapped` lists functions without comparison rules. Passing does not establish platform compatibility, absence of all timing errors or predictive power.

[Agent instructions](SKILL.md) · [All skills](../../README.md)
