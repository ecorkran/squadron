## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 7 findings | $0.0539 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 5 findings | $0.0398 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 4 findings | $0.0009 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | test/unit/test_cutover_227.py\#ctx | Critical cutover steps and the REPLICATION grant have no behavioral tests |
| deepseek4-flash | test-debt | CONCERN | deploy/setup-backup.sh:243 | `b2_lifecycle.sh` has no direct tests, and `setup-backup.sh` swallows every non-zero exit from it |
