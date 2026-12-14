## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.0612 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0063 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 5 findings | $0.0014 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 3 / disputed 0 / undecided 0 | $0.0383 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0039 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0385 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | authz/client/src/test/java/org/keycloak/authorization/client/test/ECDSAAlgorithmTest.java:41-57 | ECDSA test cannot detect the conversion bugs it targets |
| haiku-xhigh | architectural-decay | CONCERN | authz/client/src/main/java/org/keycloak/authorization/client/util/crypto/AuthzClientCryptoProvider.java:114-115 | Dead computation in `concatenatedRSToASN1DER` |
| haiku-xhigh | dependency-config-debt | CONCERN | authz/client/pom.xml:67-71 | Unused `hamcrest` test dependency |
| haiku | architectural-decay | CONCERN | authz/client/src/main/java/org/keycloak/authorization/client/util/crypto/AuthzClientCryptoProvider.java\#concatenatedRSToASN1DER | Two discarded ASN1Encoder expressions in concatenatedRSToASN1DER |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku | correctness | CONCERN | common/src/main/java/org/keycloak/common/crypto/CryptoIntegration.java\#detectProvider | Non-constant string passed as the format pattern to debugf | sol-r: ServiceLoader provider class names cannot contain `%`, so the claimed formatting failure is unreachable; the trailing comma is cosmetic.; opus-high: Java class names can't contain `%`, so passing the built string as the format pattern can't throw here; the trailing `", "` only affects how a debug log line looks and doesn't change behavior. |
