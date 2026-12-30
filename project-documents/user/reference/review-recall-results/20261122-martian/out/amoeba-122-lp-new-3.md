## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.3602 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0174 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | FAIL | src/amoeba/runner/tenant.py\#RunnerTenant.tick | The Runner has no load-tier test |
| haiku | documentation-drift | CONCERN | src/amoeba/runner/faults.py:1-5 | Stale module docstring in faults.py describes escalation as future work |
| haiku | test-debt | CONCERN | src/amoeba/runner/tenant.py\#RunnerTenant.tick | No load test for the Runner's concurrency and subprocess loop |
