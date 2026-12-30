## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 9 findings | $0.1080 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0076 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 2 findings | $0.0012 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | services/src/main/java/org/keycloak/authentication/authenticators/util/AuthenticatorUtils.java:35 | `util` and `browser` packages now depend on each other |
| haiku-xhigh | architectural-decay | CONCERN | services/src/main/java/org/keycloak/authentication/authenticators/browser/AbstractUsernameFormAuthenticator.java:257 | The "user was set before" note is parsed in two places |
| haiku-xhigh | test-debt | CONCERN | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/webauthn/passwordless/PasskeysUsernamePasswordFormTest.java:291 | The "without passkey" assertions use a `try`/`catch(Exception)` pattern that can pass for the wrong reason |
| haiku-xhigh | architectural-decay | CONCERN | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/webauthn/passwordless/PasskeysOrganizationAuthenticationTest.java:51 | Unused imports left behind after the assertion changes |
