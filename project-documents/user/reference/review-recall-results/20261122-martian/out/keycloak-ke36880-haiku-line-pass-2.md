## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.5275 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0142 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 8 → 8 findings | $0.0009 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | tests/base/src/test/java/org/keycloak/tests/admin/authz/fgap/KeycloakAdminPermissionsServerConfig.java:28 | Test suite never reaches the new V2 throw and wrong-result paths |
| haiku-xhigh | documentation-drift | CONCERN | services/src/main/java/org/keycloak/services/resources/admin/permissions/ClientPermissionEvaluator.java:95-103 | Javadoc says void `require*` methods return `true` |
| haiku-xhigh | architectural-decay | CONCERN | services/src/main/java/org/keycloak/services/resources/admin/permissions/ClientPermissionsV2.java:262-272 | Dead code in `ClientPermissionsV2` |
| haiku | test-debt | CONCERN | tests/base/src/test/java/org/keycloak/tests/admin/authz/fgap/PermissionClientTest.java\#testViewAllClients | Fixture passes `null` instead of a client representation in the "can't create a new client" check |
