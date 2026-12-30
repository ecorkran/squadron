## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 6 findings | $0.0255 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0036 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 3 findings | $0.0009 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/sentry/integrations/mixins/issues.py:411 | Unused `assignment_source` parameter added to the `sync_status_outbound` abstract |
| haiku-xhigh | test-debt | CONCERN | tests/sentry/models/test_groupassignee.py:180 | No test for the non-matching-source path or the inbound caller |
