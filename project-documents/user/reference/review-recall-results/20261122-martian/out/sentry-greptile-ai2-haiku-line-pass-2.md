## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.0439 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0055 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 7 findings | $0.0008 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/sentry/api/paginator.py\#OptimizedCursorPaginator | `OptimizedCursorPaginator` duplicates `BasePaginator.get_result` |
| haiku-xhigh | architectural-decay | CONCERN | src/sentry/spans/buffer.py:150 | `max_segment_spans` is dead, and the real limit is now a second hardcoded constant |
| haiku-xhigh | test-debt | CONCERN | src/sentry/api/endpoints/organization_auditlogs.py:73-83 | The new behavior has no tests |
| haiku | documentation-drift | CONCERN | src/sentry/api/paginator.py:176-186 | BasePaginator comment says negative offsets are allowed, but the code clamps them |
