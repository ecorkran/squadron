## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.3868 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0221 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 8 → 8 findings | $0.0009 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 3 / disputed 1 / undecided 0 | $0.0567 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0181 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 1 / undecided 0 | $0.0708 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.1027 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | scripts/cutover_304_first_purchase.py:16 | The operator's docstring omits the new gates and the estimate mode |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | type-contract-debt | CONCERN | pyproject.toml:74 | Type checking does not cover the new purchase modules or their tests | sol-r: Type-checking coverage and annotation complaints do not establish a behavior defect, and the cited configuration was unchanged.; opus-high: The finding is about mypy coverage in `pyproject.toml`, a file this change didn't touch, and about missing type annotations, which are not behavior defects. |
| haiku | correctness | CONCERN | scripts/cutover_304_checks.py\#judge_estimate | `--estimate` returns BUY for a refused verdict because the early return skips the verdict check | sol-r: Estimates emit `estimate_only`, not `refused`, and intentionally bypass spend-ceiling refusals to calculate replacement ceilings.; opus-high: spend_guard.evaluate_spend` returns `refused` only on ceiling problems (ceilings unset, over the per-pass ceiling, over the 30-day cap, or unheld jobs counted toward that cap). `--estimate` runs before the ceilings are set, and its job is to print the command that sets them, so skipping the verdict there is intended and not a defect. |
