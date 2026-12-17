## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 10 findings | $0.0400 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 7 findings | $0.0230 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 6 findings | $0.0020 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | spec/controllers/topics_controller_spec.rb | No test coverage for the unsubscribe action or its email contract |
| deepseek4-flash | test-debt | CONCERN | app/controllers/topics_controller.rb\#unsubscribe | No tests for the new endpoint or the new `unsubscribe_url` mailer argument |
