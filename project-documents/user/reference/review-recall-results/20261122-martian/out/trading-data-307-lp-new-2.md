## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.6584 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0244 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 8 → 8 findings | $0.0009 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | test/unit/scripts/test_cutover_304_first_purchase.py:143 | The tests fake the estimate, so neither FAIL shows up in the suite |
