## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 9 findings | $0.0450 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 6 findings | $0.0202 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 7 findings | $0.0009 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | src/squadron/cli/stats_views.py:178 | Alias table re-read from disk per row and per artifact |
| deepseek4-flash | architectural-decay | CONCERN | src/squadron/stats/usage_report.py:107 | `run_usage_report` re-enumerates the state read errors instead of using `STATE_READ_ERRORS` |
