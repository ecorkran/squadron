## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.6320 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0393 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | FAIL | src/amoeba/runner/tenant.py:93 | The Runner adds no load test for its tick budget or concurrent launches |
| haiku-xhigh | performance-resource | CONCERN | src/amoeba/runner/tenant.py:149 | A tick that raised reports work done, so a repeating fault spins the loop |
| haiku | test-debt | CONCERN | tests/runner/test_end_to_end.py | Test harness imports a helper module that is not in the diff |
