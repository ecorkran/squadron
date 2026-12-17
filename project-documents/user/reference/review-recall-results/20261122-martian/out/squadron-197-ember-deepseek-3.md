## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 5 findings | $0.0451 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 9 findings | $0.0315 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 6 findings | $0.0013 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| deepseek4-flash | test-debt | CONCERN | src/squadron/cli/commands/run_item.py:88 | The item-resume CLI error paths are untested |
