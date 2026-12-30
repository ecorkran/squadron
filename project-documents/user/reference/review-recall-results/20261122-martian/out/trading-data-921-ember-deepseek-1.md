## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 10 findings | $0.0655 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 9 findings | $0.0325 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 7 findings | $0.0015 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | src/manta_trading/data/acquisition/daemon/minute.py:300 | No load test for the new per-cycle scan and per-chunk query on the minute acquisition path |
| deepseek4-flash | performance-resource | CONCERN | src/manta_trading/data/gaps/repair_921.py\#cagg_freshness_for_session | The new `max(created_at)` scan runs with no `statement_timeout` |
| deepseek4-flash | documentation-drift | CONCERN | deploy/systemd/mt-minute-pass.timer:6 | The minute timer's comment no longer describes the schedule |
