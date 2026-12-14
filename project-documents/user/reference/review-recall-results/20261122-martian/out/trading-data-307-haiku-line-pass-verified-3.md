## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.5594 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0136 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 8 findings | $0.0018 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 3 / disputed 1 / undecided 0 | $0.0761 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.1052 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0592 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.1846 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | test/unit/scripts/test_cutover_304_first_purchase.py:520 | The estimate tests pin a shape and verdict the CLI never produces |
| haiku-xhigh | documentation-drift | CONCERN | scripts/cutover_304_first_purchase.py:12-25 | The operator docstring describes the old preflight and steps |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | correctness | CONCERN | scripts/purchase_verdicts.py:248-254 | The acquisition-failed label is ignored for publication buckets | sol-r: D6 explicitly requires publication buckets to have the publication-after-want-end label; an acquisition-failed label does not satisfy that rule.; opus-high: The code does what the finding says, but D6 item 3 in the slice spec (`307-slice…md:230`) and task 4.1 both say a `missing`, `pending` or `edge_unknown` session fails unless it is labelled `publication after want end`. The code follows that contract, so this is not a defect. |
| haiku | correctness | CONCERN | scripts/cutover_304_checks.py\#judge_estimate | `--estimate` reports BUY for a refused verdict because the verdict check is skipped | sol-r: The producer emits `estimate_only` for estimates, and `refused` represents ceiling breaches, which this scope-only mode intentionally ignores.; opus-high: Every `refused` verdict comes from a spending-limit (ceiling) breach: a limit not set, the per-pass limit exceeded, or the 30-day cap exceeded, including unheld jobs that count toward that cap (`spend_guard.py:243-269`); a disk-space problem adds a reason but never changes the verdict. So `--estimate` cannot report BUY for a refusal that has nothing to do with the ceilings, which is exactly the case it is designed to let through. |
