## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 5 findings | $0.0133 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 8 findings | $0.0189 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 7 → 4 findings | $0.0008 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | spec/components/validators/email_validator_spec.rb:11 | No integration test for the blocked-signup path or the client/server rejection contract |
| deepseek4-flash | test-debt | CONCERN | spec/components/validators/email_validator_spec.rb:11 | Extracted validator specs stub out the behaviour they should verify and leave the domain logic untested |
