## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.2080 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0069 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0006 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | authz/client/src/main/java/org/keycloak/authorization/client/AuthzClient.java:94-97 | `AuthzClient.create()` installs a process-wide provider from a library factory method |
| haiku-xhigh | other | CONCERN | common/src/main/java/org/keycloak/common/crypto/CryptoProvider.java:44 | `CryptoProvider.order()` is abstract, which breaks external implementers |
| haiku-xhigh | architectural-decay | CONCERN | authz/client/src/main/java/org/keycloak/authorization/client/util/crypto/AuthzClientCryptoProvider.java:114-115 | Dead statements in `concatenatedRSToASN1DER` |
| haiku-xhigh | test-debt | CONCERN | authz/client/src/test/java/org/keycloak/authorization/client/test/ECDSAAlgorithmTest.java:41-56 | `ECDSAAlgorithmTest` cannot detect a wrong signature |
| haiku | test-debt | CONCERN | authz/client/src/test/java/org/keycloak/authorization/client/test/ECDSAAlgorithmTest.java\#ECDSAAlgorithmTest | ECDSA384/512 tests use a default EC key, so the fixture does not match the algorithm under test |
