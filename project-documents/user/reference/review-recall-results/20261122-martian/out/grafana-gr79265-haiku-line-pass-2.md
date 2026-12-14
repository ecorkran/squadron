## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.0403 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0047 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 5 findings | $0.0005 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | pkg/services/anonymous/anonimpl/client.go:44-50 | Auth path now waits on DB writes |
| haiku-xhigh | dependency-config-debt | CONCERN | conf/defaults.ini:592 | `device_limit` is undocumented |
| haiku-xhigh | test-debt | CONCERN | pkg/services/anonymous/anonimpl/anonstore/database_test.go:51 | New enforcement paths have no tests |
