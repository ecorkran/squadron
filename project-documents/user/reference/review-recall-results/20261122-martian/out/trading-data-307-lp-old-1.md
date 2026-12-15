## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.5017 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0108 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 9 findings | $0.0017 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | test/unit/scripts/test_cutover_304_checks.py:80 | The test fixtures use `"allowed"`, a verdict the real estimate never returns |
