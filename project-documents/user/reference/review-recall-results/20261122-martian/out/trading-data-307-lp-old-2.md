## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.4547 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0132 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 7 → 6 findings | $0.0019 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | test/unit/scripts/test_cutover_304_checks.py:80 | Test fixtures use verdicts the CLI never emits in estimate mode |
