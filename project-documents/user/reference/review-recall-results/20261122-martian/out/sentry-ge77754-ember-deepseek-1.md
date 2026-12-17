## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 7 findings | $0.0127 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 9 findings | $0.0108 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0008 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | architectural-decay | CONCERN | src/sentry/integrations/mixins/issues.py:411-418 | sync_status_outbound gains a dead, unwired assignment_source parameter |
| muse-ember | test-debt | CONCERN | tests/sentry/models/test_groupassignee.py\#GroupAssigneeTestCase.test_assignee_sync_outbound_assign_with_matching_source_integration | No test coverage for deassign source-matching, cross-integration propagation, or round-trip |
| deepseek4-flash | architectural-decay | CONCERN | src/sentry/integrations/mixins/issues.py:411 | `assignment_source` added to the abstract `sync_status_outbound` but no caller ever passes it |
| deepseek4-flash | architectural-decay | CONCERN | src/sentry/models/groupassignee.py:15 | New top-level `sentry.integrations` import in a `models` module breaks the file's own lazy-import pattern |
| deepseek4-flash | test-debt | CONCERN | tests/sentry/integrations/services/test_assignment_source.py:33 | Tests do not exercise the behaviour most at risk, and assert a weak property |
