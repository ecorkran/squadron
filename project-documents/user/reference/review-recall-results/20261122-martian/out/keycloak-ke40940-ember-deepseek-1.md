## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 4 findings | $0.0076 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 4 findings | $0.0082 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 2 → 1 findings | $0.0006 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | tests/base/src/test/java/org/keycloak/tests/admin/group/GroupTest.java:119 | Concurrency test does not guarantee overlap, join the reader thread, or terminate on failure |
| deepseek4-flash | test-debt | CONCERN | tests/base/src/test/java/org/keycloak/tests/admin/group/GroupTest.java:118-158 | Newly added concurrency test leaks a non-daemon thread and can pass without observing any failure |
