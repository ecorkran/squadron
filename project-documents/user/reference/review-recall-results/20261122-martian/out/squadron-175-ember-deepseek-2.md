## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 10 findings | $0.0450 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 9 findings | $0.0216 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 13 → 9 findings | $0.0027 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | src/squadron/cli/stats_views.py:175 | Alias table is re-read from disk once per row in stats paths |
| muse-ember | test-debt | CONCERN | tests/pipeline/test_state_usage.py\#test_usage_record_survives_save_and_load | No tests persist loop, fan-out, split-review, or gate-judge usage end to end |
