## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.5765 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0163 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/tick/tick_coverage.py:81 | Synchronous work over unbounded history inside async builders |
| haiku-xhigh | test-debt | CONCERN | src/manta_trading/data/tick/status_reads.py:154 | The coverage tick_trade scan has no performance evidence or load test |
