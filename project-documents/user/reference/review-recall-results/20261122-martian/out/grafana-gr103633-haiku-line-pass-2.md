## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.0354 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0051 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 3 → 3 findings | $0.0004 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | pkg/services/authz/rbac/service_test.go:973-995 | Denial-cache test passes without the denial cache |
