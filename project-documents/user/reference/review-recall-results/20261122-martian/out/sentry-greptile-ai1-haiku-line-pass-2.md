## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 9 findings | $0.0319 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0036 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0012 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/sentry/api/paginator.py:821-911 | The optimized branch duplicates `BasePaginator.get_result` |
| haiku-xhigh | test-debt | CONCERN | src/sentry/api/paginator.py\#OptimizedCursorPaginator | New pagination paths have no tests |
| haiku-xhigh | documentation-drift | CONCERN | src/sentry/utils/cursors.py:26-27 | Comments and docstrings claim performance and behavior the code does not have |
| haiku | documentation-drift | CONCERN | src/sentry/api/paginator.py\#BasePaginator.get_result | Comment in BasePaginator says negative offsets are allowed, but the code clamps them to zero |
| haiku | documentation-drift | CONCERN | src/sentry/utils/cursors.py:26 | Comment in Cursor claims negative-offset support, but the change is only an `int()` cast |
