## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.0749 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0110 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 7 → 6 findings | $0.0006 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | FAIL | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/AssertEvents.java:483 | `isAccessTokenId` grant check is inverted and reads the wrong characters |
| haiku-xhigh | documentation-drift | CONCERN | server-spi-private/src/main/java/org/keycloak/protocol/oidc/grants/OAuth2GrantTypeFactory.java:30 | Javadoc says shortcuts are 3 letters, but the encoder requires exactly 2 |
| haiku-xhigh | test-debt | CONCERN | services/src/test/java/org/keycloak/protocol/oidc/encode/DefaultTokenContextEncoderProviderTest.java:77-85 | `testIncorrectGrantType` passes because of an NPE, not the rule it names |
| haiku | test-debt | CONCERN | services/src/test/java/org/keycloak/protocol/oidc/encode/DefaultTokenContextEncoderProviderTest.java\#testIncorrectGrantType | `testIncorrectGrantType` passes for the wrong reason |
