## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 11 findings | $0.0258 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 11 findings | $0.0147 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 12 → 9 findings | $0.0019 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | misc/theme-verifier/src/test/java/org/keycloak/themeverifier/VerifyMessagePropertiesTest.java\#verifyIllegalHtmlTagDetected | New tests assert only loose substrings, cover no valid cases, and the duplicate-key test was weakened |
| deepseek4-flash | test-debt | CONCERN | misc/theme-verifier/src/test/java/org/keycloak/themeverifier/VerifyMessagePropertiesTest.java:36-53 | New tests only assert positive detection; no test covers the "valid HTML accepted" path or non-HTML values |
