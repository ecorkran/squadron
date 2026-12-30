## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 9 findings | $0.0303 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0026 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 5 findings | $0.0006 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | tests/base/src/test/java/org/keycloak/tests/admin/group/GroupTest.java:118-158 | The regression test's only check is "no exception", so it cannot see what the fix changed |
| haiku-xhigh | performance-resource | CONCERN | tests/base/src/test/java/org/keycloak/tests/admin/group/GroupTest.java:136-157 | Reader thread is never joined and is not stopped on failure |
