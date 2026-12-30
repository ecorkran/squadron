## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.1570 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0071 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 6 findings | $0.0007 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 4 / disputed 0 / undecided 0 | $0.0490 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0047 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0342 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/federation/storage/BackwardsCompatibilityUserStorageTest.java:240-269 | Recovery-code tests cover only the happy path |
| haiku | other | CONCERN | testsuite/integration-arquillian/tests/base/src/test/java/org/keycloak/testsuite/federation/storage/BackwardsCompatibilityUserStorageTest.java\#configureBrowserFlowWithRecoveryAuthnCodes | Config alias typo "delayed-suthenticator-config" in the test flow setup |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku | correctness | CONCERN | services/src/main/java/org/keycloak/authentication/authenticators/browser/RecoveryAuthnCodesFormAuthenticator.java:80 | RecoveryAuthnCodesUtils used in the form authenticator with no import visible in the diff | sol-r: The file already imports org.keycloak.models.utils.RecoveryAuthnCodesUtils.; opus-high: The import is already there: `import org.keycloak.models.utils.RecoveryAuthnCodesUtils;` is at line 17, and `getCredential(UserModel)` is defined in `RecoveryAuthnCodesUtils.java:56`, so nothing stops it compiling. |
