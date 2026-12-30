## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 6 findings | $0.0327 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 8 findings | $0.0253 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0016 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | pkg/services/authz/rbac/service_test.go:982 | Denial-cache test cannot detect a broken denial short-circuit |
| deepseek4-flash | performance-resource | CONCERN | pkg/services/authz/rbac/service.go:153 | Denial cache is unbounded and write-amplified by unauthenticated probes |
| deepseek4-flash | test-debt | CONCERN | pkg/services/authz/rbac/service_test.go:333 | Deleted cache-hit test leaves dead scaffolding; no coverage for the new negative-cache branches |
