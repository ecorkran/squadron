## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 6 findings | $0.0283 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0024 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 5 findings | $0.0007 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | FAIL | test/javascripts/lib/utilities-test.js.es6:52-61 | Existing JS test now fails and was not updated |
| haiku-xhigh | test-debt | CONCERN | spec/controllers/uploads_controller_spec.rb:29-40 | New server-side behavior has no test coverage |
| haiku | architectural-decay | CONCERN | app/models/optimized_image.rb:145-152 | Second `self.downsize` definition silently overrides the first, leaving the `max_width, max_height` version unreachable |
