## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 9 findings | $0.0335 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 8 findings | $0.0116 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 8 → 7 findings | $0.0024 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | FAIL | authz/client/src/test/java/org/keycloak/authorization/client/test/ECDSAAlgorithmTest.java\#test | ECDSA test does not test ES384/ES512 keys, real DER lengths, or the CryptoIntegration path it is meant to enable |
| muse-ember | architectural-decay | CONCERN | authz/client/src/main/java/org/keycloak/authorization/client/util/crypto/AuthzClientCryptoProvider.java\#concatenatedRSToASN1DER | Dead ASN1Encoder calls in concatenatedRSToASN1DER |
| muse-ember | dependency-config-debt | CONCERN | authz/client/pom.xml:68-69 | Hamcrest test dependency is unused and has no version managed in this project |
| deepseek4-flash | architectural-decay | CONCERN | common/src/main/java/org/keycloak/common/crypto/CryptoProvider.java:44 | `CryptoProvider.order()` is a breaking source/binary change with no default |
| deepseek4-flash | test-debt | CONCERN | authz/client/src/test/java/org/keycloak/authorization/client/test/ECDSAAlgorithmTest.java:46-58 | Error handling inside `AuthzClientCryptoProvider` and its selection has no coverage at all |
