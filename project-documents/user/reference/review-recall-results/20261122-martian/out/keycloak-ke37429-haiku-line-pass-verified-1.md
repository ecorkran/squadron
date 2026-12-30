## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.2180 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0140 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 8 → 6 findings | $0.0007 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 0 / undecided 0 | $0.0100 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0081 |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | misc/theme-verifier/src/test/java/org/keycloak/themeverifier/VerifyMessagePropertiesTest.java:33 | Duplicate-key assertion was weakened without need |
| haiku-xhigh | test-debt | CONCERN | misc/theme-verifier/src/test/java/org/keycloak/themeverifier/VerifyMessagePropertiesTest.java:30-52 | New verifier behavior has no positive-path tests |
