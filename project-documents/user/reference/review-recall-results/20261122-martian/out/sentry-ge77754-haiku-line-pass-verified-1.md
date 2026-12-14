## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.0265 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0038 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0005 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 0 / undecided 0 | $0.0303 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0264 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0590 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/sentry/integrations/mixins/issues.py:411-418 | New `assignment_source` parameter on `sync_status_outbound` is unused and breaks the contract |
| haiku-xhigh | test-debt | CONCERN | tests/sentry/models/test_groupassignee.py:180-221 | Tests miss the inbound path and the non-matching-source path |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku | correctness | CONCERN | src/sentry/integrations/utils/sync.py\#sync_group_assignee_outbound | `to_dict()` output contains a raw `datetime`, which is passed as a Celery task kwarg | sol-r: Celery is configured to use pickle, which preserves the datetime through the task boundary.; opus-high: Sentry sets `CELERY_TASK_SERIALIZER = "pickle"` and accepts only pickle (`src/sentry/conf/server.py:739-741`), so `queued` crosses the task boundary as a `datetime` and the JSON failure described can't happen. |
