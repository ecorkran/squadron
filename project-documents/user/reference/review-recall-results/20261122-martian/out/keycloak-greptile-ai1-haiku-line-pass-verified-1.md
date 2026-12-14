## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 7 findings | $0.0425 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0082 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 3 findings | $0.0012 |
| verify haiku-xhigh > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0169 |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/webauthn/passwordless/PasskeysUsernameFormTest.java:202 | An unchanged test asserts the passkey form is absent after a username is entered |
| haiku-xhigh | test-debt | CONCERN | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/webauthn/passwordless/PasskeysUsernamePasswordFormTest.java:291-296 | Absence checks swallow every exception |
| haiku-xhigh | architectural-decay | CONCERN | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/webauthn/passwordless/PasskeysOrganizationAuthenticationTest.java:51 | Unused imports left behind by this diff |
| haiku-xhigh | architectural-decay | CONCERN | services/src/main/java/org/keycloak/authentication/authenticators/util/AuthenticatorUtils.java:125-133 | Duplicated re-authentication check and a browser/util package cycle |
