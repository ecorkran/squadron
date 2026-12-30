## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 7 findings | $0.0397 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 5 findings | $0.0224 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 3 → 2 findings | $0.0010 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | documentation-drift | CONCERN | playwright.config.ts:6-7 | E2E comments still claim a production artifact and name the wrong spec |
| deepseek4-flash | documentation-drift | CONCERN | src/chart/chart-operations.ts:77 | `error` is documented as the first failure but is overwritten by every later failure |
