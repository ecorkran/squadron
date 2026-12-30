## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.2713 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0140 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 5 findings | $0.0016 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | misc/theme-verifier/src/test/java/org/keycloak/themeverifier/VerifyMessagePropertiesTest.java:29-52 | Tests only cover the failure paths |
