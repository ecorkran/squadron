## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 6 findings | $0.0569 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 12 findings | $0.0330 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0008 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | src/manta_trading/data/tick/status_reads.py\#raw_counts | Raw-count scan is unfiltered by shape and repeated per product with no load bound |
| muse-ember | test-debt | CONCERN | test/integration/data/test_tick_status_build.py\#test_status_buckets_contracts_and_json | Wanted-range and calendar-outage paths are untested |
| deepseek4-flash | test-debt | CONCERN | src/manta_trading/data/tick/tick_coverage.py | No load test for the `coverage` `tick_trade` scan |
| deepseek4-flash | test-debt | CONCERN | src/manta_trading/cli/commands/tick_status_render.py | `tick_status_render` helpers have no unit tests |
