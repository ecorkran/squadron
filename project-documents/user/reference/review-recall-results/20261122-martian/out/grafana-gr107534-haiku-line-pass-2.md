## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 4 findings | $0.0406 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0026 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 3 → 2 findings | $0.0006 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | public/app/plugins/datasource/loki/shardQuerySplitting.test.ts:112 | Tests pin the redundant calls and miss the ad hoc filter path |
| haiku | test-debt | CONCERN | public/app/plugins/datasource/loki/shardQuerySplitting.test.ts:109-112 | Expected `applyTemplateVariables` call count changed from 1 to 5 |
