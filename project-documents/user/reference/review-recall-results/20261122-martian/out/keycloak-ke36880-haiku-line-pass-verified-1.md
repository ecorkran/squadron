## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.3569 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0149 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 9 findings | $0.0019 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 4 / disputed 0 / undecided 0 | $0.0805 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 1 / undecided 0 | $0.0474 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0352 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | services/src/main/java/org/keycloak/services/resources/admin/permissions/ClientPermissionsV2.java\#hasPermission | Per-client evaluation ignores all-clients grants, unlike the users implementation, and no test covers the overlap |
| haiku-xhigh | architectural-decay | CONCERN | services/src/main/java/org/keycloak/services/resources/admin/permissions/ClientPermissionsV2.java:262 | Dead code and a repeated evaluation loop in ClientPermissionsV2 |
| haiku-xhigh | documentation-drift | CONCERN | services/src/main/java/org/keycloak/services/resources/admin/permissions/ClientPermissionEvaluator.java:95-103 | Javadoc on `requireView` and `requireViewClientScopes` says "Returns true" |
| haiku-xhigh | test-debt | CONCERN | tests/base/src/test/java/org/keycloak/tests/admin/authz/fgap/PermissionClientTest.java | The new tests never exercise the paths that fail above |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku | consistency-rot | CONCERN | tests/base/src/test/java/org/keycloak/tests/admin/authz/fgap/PermissionClientTest.java | JUnit 4 `fail` is statically imported into a JUnit 5 test class | sol-r: Using JUnit 4’s fail assertion in a JUnit 5 test is not itself a behavioral defect.; opus-high: org.junit.Assert.fail` throws an `AssertionError`, which JUnit 5 reports as a failure in the same way. Mixing the JUnit 4 import into a JUnit 5 class is a style and consistency problem, not a behavior defect. |
