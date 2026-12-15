## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.6711 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0248 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 8 → 8 findings | $0.0016 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | test/unit/scripts/test_cutover_304_checks.py:59-82 | Tests model `plan_summary`, not the payload the CLI prints |
| haiku-xhigh | documentation-drift | CONCERN | scripts/cutover_304_first_purchase.py:12-25 | Header docs contradict the code |
