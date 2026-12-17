## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 9 findings | $0.0625 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 7 findings | $0.0259 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 11 → 9 findings | $0.0013 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| deepseek4-flash | performance-resource | CONCERN | src/squadron/stats/reviews_report.py\#_record | Per-row alias-registry reads in the report render path |
