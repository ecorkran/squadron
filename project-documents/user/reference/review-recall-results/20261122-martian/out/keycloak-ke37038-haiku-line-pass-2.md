## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.1777 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0125 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 5 findings | $0.0014 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | services/src/main/java/org/keycloak/services/resources/admin/GroupsResource.java:113-114 | Global group `canView()` is re-evaluated for every group |
| haiku-xhigh | test-debt | CONCERN | tests/base/src/test/java/org/keycloak/tests/admin/authz/fgap/GroupResourceTypeEvaluationTest.java | Test coverage misses the new failure modes |
| haiku-xhigh | documentation-drift | CONCERN | services/src/main/java/org/keycloak/services/resources/admin/permissions/GroupPermissionEvaluator.java:140-147 | `getGroupIdsWithViewPermission` contract is wrong and ambiguous |
