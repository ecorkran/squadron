## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 6 findings | $0.0436 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 9 findings | $0.0295 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 7 findings | $0.0016 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | app/controllers/groups_controller.rb:22-26 | Public members endpoint accepts unbounded and invalid limit/offset values |
| muse-ember | test-debt | CONCERN | spec/controllers/groups_controller_spec.rb:70-83 | New pagination and member endpoints lack valid test coverage |
| deepseek4-flash | performance-resource | CONCERN | app/controllers/groups_controller.rb:22-23 | `members` endpoint trusts client-supplied `limit`/`offset` without bounds checking |
| deepseek4-flash | test-debt | CONCERN | spec/controllers/groups_controller_spec.rb:79 | Pagination behavior is untested; several edge-case tests were deleted without replacement |
