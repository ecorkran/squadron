## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 7 findings | $0.0159 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 6 findings | $0.0212 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 7 → 4 findings | $0.0020 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | packages/app-store/index.ts:1-31 | Eagerly evaluating every dynamic import defeats lazy loading and risks unhandled rejections |
| muse-ember | test-debt | CONCERN | apps/web/test/lib/getSchedule.test.ts:1374 | No tests cover the async dynamic-loading conversion |
| deepseek4-flash | test-debt | CONCERN | packages/app-store/index.ts | No test coverage for the async app-store registry migration |
