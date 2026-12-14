## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.1905 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0056 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 5 findings | $0.0006 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | app/controllers/topics_controller.rb\#unsubscribe | No specs cover the new endpoint or its write path |
| haiku-xhigh | other | CONCERN | app/models/topic_user.rb:8-13 | Unrelated refactors and formatting churn mixed into the feature |
