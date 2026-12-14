## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 7 findings | $0.0345 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0032 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 4 findings | $0.0005 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | app/assets/javascripts/discourse/controllers/create_account_controller.js:69-74 | New error contract and client rejection branch are untested |
| haiku | test-debt | CONCERN | spec/models/blocked_email_spec.rb:28 | Spec relies on a `be_within_one_second_of` matcher that is not in core RSpec |
