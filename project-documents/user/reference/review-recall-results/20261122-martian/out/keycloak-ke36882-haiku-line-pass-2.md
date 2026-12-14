## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 7 findings | $0.0295 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0042 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | docs/guides/operator/advanced-configuration.adoc:448-449 | Operator docs say the Operator fails without `rolling-updates`, but no code enforces this |
| haiku-xhigh | test-debt | CONCERN | quarkus/tests/integration/src/test/java/org/keycloak/it/cli/dist/UpdateCommandDistTest.java:46-50 | Exit codes that form the documented contract are not asserted by any test |
