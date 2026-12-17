## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 11 findings | $0.0496 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 7 findings | $0.0205 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 11 → 7 findings | $0.0021 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | tests/base/src/test/java/org/keycloak/tests/admin/authz/fgap/GroupResourceTypeEvaluationTest.java | New tests miss the failure modes introduced by the V2 group evaluator |
| deepseek4-flash | test-debt | CONCERN | tests/base/src/test/java/org/keycloak/tests/admin/authz/fgap/GroupResourceTypeEvaluationTest.java\#testManageAllGroups | New test suite does not cover the view-only case or the group-prefilter path |
