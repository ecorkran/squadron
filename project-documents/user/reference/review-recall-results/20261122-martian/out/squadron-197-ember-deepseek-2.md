## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 9 findings | $0.0679 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 7 findings | $0.0351 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 7 findings | $0.0022 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| deepseek4-flash | performance-resource | CONCERN | src/squadron/pipeline/batch_report.py\#_write_atomic | `_write_atomic` leaks its temp file when the rename fails |
| deepseek4-flash | performance-resource | CONCERN | src/squadron/pipeline/item_resume.py\#_reconcile | `report.write()` runs synchronously on the event loop in the item-resume path |
