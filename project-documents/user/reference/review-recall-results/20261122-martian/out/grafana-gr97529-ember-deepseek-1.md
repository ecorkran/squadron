## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 7 findings | $0.0165 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 9 findings | $0.0250 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 7 → 5 findings | $0.0009 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | pkg/storage/unified/resource/server.go:258 | Eager initialization in constructor is uncancellable and has no reachable shutdown |
| muse-ember | test-debt | CONCERN | pkg/server/module_server_test.go:35-38 | Postgres coverage removed from module server integration test |
| deepseek4-flash | test-debt | CONCERN | pkg/server/module_server_test.go:36 | Postgres integration test disabled instead of fixed |
| deepseek4-flash | architectural-decay | CONCERN | pkg/storage/unified/search/bleve.go:96 | `bleveBackend.log` is now a dead field, and the removed log line leaves the "check last RV" check silently dropped |
