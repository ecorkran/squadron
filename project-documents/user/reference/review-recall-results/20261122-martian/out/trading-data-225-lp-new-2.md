## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 15 findings | $0.3583 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0076 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/tick/status_reads.py:166-173 | Coverage's raw count is a nested loop of every trade against every session |
| haiku-xhigh | test-debt | CONCERN | test/integration/data/test_tick_status_build.py | No test runs a tiered product's wanted range |
