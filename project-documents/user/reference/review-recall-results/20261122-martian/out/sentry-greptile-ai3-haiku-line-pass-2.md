## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.0450 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0046 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/sentry/api/helpers/error_upsampling.py:31-38 | Cache contradicts the documented "read fresh" contract |
| haiku-xhigh | architectural-decay | CONCERN | src/sentry/api/helpers/error_upsampling.py:67-74 | `invalidate_upsampling_cache` is dead code |
| haiku-xhigh | architectural-decay | CONCERN | src/sentry/api/endpoints/organization_events_stats.py:218-233 | Transformation is computed three times in `_get_event_stats` |
| haiku-xhigh | architectural-decay | CONCERN | src/sentry/testutils/factories.py:344-357 | Test helper re-implements production sampling logic without its gates |
| haiku-xhigh | test-debt | CONCERN | tests/sentry/api/helpers/test_error_upsampling.py | Test coverage misses the public entry point and the wired-in branches |
| haiku-xhigh | other | CONCERN | src/sentry/search/events/datasets/discover.py:1041-1052 | `upsampled_count` is publicly selectable on every dataset |
| haiku-xhigh | other | CONCERN | src/sentry/api/helpers/error_upsampling.py:22 | Trailing whitespace on blank lines in new code |
