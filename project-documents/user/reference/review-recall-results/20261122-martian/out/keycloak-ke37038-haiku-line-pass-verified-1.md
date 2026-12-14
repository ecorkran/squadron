## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 7 findings | $0.4047 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0122 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 5 findings | $0.0013 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0562 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 2 / undecided 0 | $0.0436 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 2 / undecided 0 | $0.0741 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | tests/base/src/test/java/org/keycloak/tests/admin/authz/fgap/GroupResourceTypeEvaluationTest.java\#testManageAllGroups | The new V2 group code has no tests for its failure paths |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku | security-hygiene | CONCERN | services/src/main/java/org/keycloak/services/resources/admin/permissions/../../UsersResource.java\#searchForUser | `searchForUser` drops the per-user `usersEvaluator::canView` filter, so search results are no longer checked per user | sol-r: toRepresentation` explicitly filters the user stream with `usersEvaluator::canView`.; opus-high: toRepresentation` (UsersResource.java:460) still runs `userModels.filter(usersEvaluator::canView)`, so search results are still checked per user. |
| haiku | correctness | CONCERN | services/src/main/java/org/keycloak/services/resources/admin/permissions/UserPermissionsV2.java\#canView | V2 user `canView`/`canManage` no longer grant the `ADMIN` role | sol-r: The `admin` realm role includes all realm-management roles as composites, including `manage-users` and `view-users`.; opus-high: hasOneAdminRole` looks only at client roles on the realm-management or master-admin client (MgmtPermissions.java:173), so an `admin` check there never matched anything; real admins get `manage-users` through the composite admin roles, so access is unchanged. |
