## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 9 findings | $0.0165 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 7 findings | $0.0201 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 11 → 7 findings | $0.0025 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | pkg/apiserver/rest/dualwriter_mode3_test.go:17 | Mode3 unit tests cannot distinguish the two stores and never assert the legacy call |
| deepseek4-flash | test-debt | CONCERN | pkg/apiserver/rest/dualwriter_mode3_test.go:26 | New Mode 3 tests do not exercise dual writing or metrics |
| deepseek4-flash | dependency-config-debt | CONCERN | go.work.sum:408 | Duplicate entry added to go.work.sum |
