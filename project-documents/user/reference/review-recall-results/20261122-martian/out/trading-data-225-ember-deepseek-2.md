## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 7 findings | $0.0383 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 4 findings | $0.0266 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0009 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | src/manta_trading/data/tick/tick_coverage.py\#_session_row | Status/coverage reads are unbounded, repeated, and quadratic in the range size |
| muse-ember | test-debt | CONCERN | unverified | No load test covers the new tick_trade scan path |
| deepseek4-flash | test-debt | CONCERN | test/integration/data/test_tick_status_build.py:60-97 | The tier-configured wanted-range path of `build_status` has no test |
