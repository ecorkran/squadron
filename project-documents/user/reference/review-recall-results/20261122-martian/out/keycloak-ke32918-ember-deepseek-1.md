## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 7 findings | $0.0491 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 5 findings | $0.0146 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 3 findings | $0.0008 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/organization/cache/OrganizationCacheTest.java:381 | Test cleanup registers removal of the literal alias "alias" instead of the created IDPs |
| muse-ember | test-debt | CONCERN | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/organization/cache/OrganizationCacheTest.java\#testCacheIDPForLogin | New cache test leaves the organization-toggle and several transition paths untested |
| deepseek4-flash | architectural-decay | CONCERN | model/infinispan/src/main/java/org/keycloak/models/cache/infinispan/idp/InfinispanIdentityProviderStorageProvider.java:214-253 | `getForLogin` cache implementation is a near-verbatim copy of `getByOrganization` |
| deepseek4-flash | test-debt | CONCERN | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/organization/cache/OrganizationCacheTest.java:381 | Test cleanup registers the literal alias `"alias"` instead of the created IDP aliases |
