## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 10 findings | $0.0349 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 9 findings | $0.0176 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 12 → 6 findings | $0.0027 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | services/src/test/java/org/keycloak/protocol/oidc/encode/DefaultTokenContextEncoderProviderTest.java\#before | Test coverage exercises only decode round-trips, not the behaviours that broke |
| deepseek4-flash | test-debt | CONCERN | services/src/test/java/org/keycloak/protocol/oidc/encode/DefaultTokenContextEncoderProviderTest.java\#testIncorrectGrantType | `testIncorrectGrantType` passes only because of a `NullPointerException`, and swallows all runtime exceptions |
