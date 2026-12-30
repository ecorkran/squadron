## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.0493 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0069 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 8 → 7 findings | $0.0006 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | spec/controllers/groups_controller_spec.rb:71-85 | Existing pending spec still asserts the old response shape, and the new behavior is untested |
