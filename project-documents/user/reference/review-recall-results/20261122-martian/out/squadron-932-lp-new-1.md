## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.5570 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0258 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/sdk_session.py:323-327 | Synchronous config and state I/O runs inside async functions |
| haiku-xhigh | documentation-drift | CONCERN | src/squadron/review/models.py:215 | Comments describe behavior the code no longer has |
| haiku | test-debt | CONCERN | tests/config/test_keys.py:136 | `get_typed_config` used in new test without a visible import |
