## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 9 findings | $0.0403 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 11 findings | $0.0155 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 7 findings | $0.0013 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | architectural-decay | CONCERN | services/src/main/java/org/keycloak/services/resources/admin/permissions/ClientPermissionsV2.java:51 | Dead code and duplicated permission-evaluation logic in the new V2 class |
| muse-ember | test-debt | CONCERN | tests/base/src/test/java/org/keycloak/tests/admin/authz/fgap/PermissionClientTest.java | Critical V2 paths have no test coverage |
| deepseek4-flash | architectural-decay | CONCERN | services/src/main/java/org/keycloak/services/resources/admin/permissions/ClientPermissionsV2.java\#getEvaluationContext | Dead code and duplicated evaluation loops in the new class |
| deepseek4-flash | documentation-drift | CONCERN | services/src/main/java/org/keycloak/services/resources/admin/permissions/ClientPermissionEvaluator.java\#requireView | New public interface methods documented with wrong descriptions for `void` methods |
| deepseek4-flash | test-debt | CONCERN | tests/base/src/test/java/org/keycloak/tests/admin/authz/fgap/PermissionClientTest.java | New scope `map-roles-client-scope` and `getClientsWithPermission` are untested |
