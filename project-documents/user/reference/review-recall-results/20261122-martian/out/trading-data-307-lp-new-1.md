## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.4935 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.0218 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 12 → 12 findings | $0.0014 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | scripts/cutover_304_first_purchase.py:16 | The operator's runbook docstring omits the gates and the estimate mode |
| haiku | architectural-decay | CONCERN | scripts/cutover_304_first_purchase.py | `EXIT_USAGE` is defined but never used |
