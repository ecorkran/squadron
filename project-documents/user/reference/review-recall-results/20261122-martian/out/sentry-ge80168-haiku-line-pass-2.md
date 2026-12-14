## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 7 findings | $0.0419 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0060 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 3 findings | $0.0010 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | tests/sentry/workflow_engine/processors/test_detector.py:536-560 | Occurrence assertions can't detect content errors |
| haiku-xhigh | documentation-drift | CONCERN | src/sentry/workflow_engine/processors/detector.py:230 | Stale docstring says `evaluate` returns a list |
| haiku | test-debt | CONCERN | tests/sentry/workflow_engine/processors/test_detector.py\#build_mock_occurrence_and_event | `build_mock_occurrence_and_event` takes a `value` argument it never uses, and several call sites pass values that don't match their packets |
