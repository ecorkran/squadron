## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.2220 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0050 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/organization/cache/OrganizationCacheTest.java\#testCacheIDPForLogin | The new test misses the paths where the caches can go stale |
| haiku-xhigh | test-debt | CONCERN | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/organization/cache/OrganizationCacheTest.java:381 | Cleanup registers a literal `"alias"`, so created IDPs leak and the expected counts depend on test order |
| haiku-xhigh | architectural-decay | CONCERN | model/infinispan/src/main/java/org/keycloak/models/cache/infinispan/idp/InfinispanIdentityProviderStorageProvider.java:214-255 | `getForLogin` duplicates the cache protocol of `getByOrganization` |
| haiku | test-debt | CONCERN | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/organization/cache/OrganizationCacheTest.java\#testCacheIDPForLogin | Test cleanup registers `"alias"` instead of the IDP alias it created |
