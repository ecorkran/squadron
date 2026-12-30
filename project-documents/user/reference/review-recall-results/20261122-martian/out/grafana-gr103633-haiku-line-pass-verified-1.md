## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 9 findings | $0.0423 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0051 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0197 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | pkg/services/authz/rbac/service_test.go:979-982 | Denial-cache test would pass without the denial short-circuit |
| haiku-xhigh | performance-resource | CONCERN | pkg/services/authz/rbac.go:101-105 | In-process authz client lost its 30s client-side cache without explanation |
| haiku-xhigh | performance-resource | CONCERN | pkg/services/authz/rbac/service.go:116 | Denial cache keyspace is unbounded and driven by request input |
| haiku | test-debt | CONCERN | pkg/services/authz/rbac/service_test.go\#TestService_CacheCheck | Deny-cache test sets the permission cache to `false`, so it does not prove the denial cache takes precedence |
