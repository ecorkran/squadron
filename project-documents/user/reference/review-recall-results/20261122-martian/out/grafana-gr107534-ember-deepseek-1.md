## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 5 findings | $0.0265 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 6 findings | $0.0106 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0018 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | public/app/plugins/datasource/loki/querySplitting.test.ts:75 | New tests mock `$__auto` interpolation that production deliberately does not do |
| muse-ember | test-debt | CONCERN | public/app/plugins/datasource/loki/shardQuerySplitting.test.ts:112 | Shard test codifies five interpolation calls and uses a mutating mock |
| deepseek4-flash | test-debt | CONCERN | public/app/plugins/datasource/loki/shardQuerySplitting.test.ts:56-60 | Tests mutate the datasource's targets in place via mocked `applyTemplateVariables` |
