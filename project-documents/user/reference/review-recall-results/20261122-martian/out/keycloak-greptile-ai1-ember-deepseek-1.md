## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 6 findings | $0.0243 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 8 findings | $0.0144 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 7 → 4 findings | $0.0015 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/webauthn/passwordless/PasskeysUsernameFormTest.java\#webauthnLoginWithDiscoverableKey_reauthentication | New tests do not cover the regressed initial-login and identity-first external-key paths |
| deepseek4-flash | architectural-decay | CONCERN | services/src/main/java/org/keycloak/authentication/authenticators/util/AuthenticatorUtils.java:35 | New package cycle: `authentication.authenticators.util` now depends on `authentication.authenticators.browser` |
| deepseek4-flash | test-debt | CONCERN | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/webauthn/passwordless/PasskeysUsernamePasswordFormTest.java:291-295 | Substring assertions on absence of the webauthn form are inverted/indirect and mask errors |
