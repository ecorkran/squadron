## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 9 findings | $0.0436 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0061 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 2 → 1 findings | $0.0004 |
| verify haiku-xhigh > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/sentry/workflow_engine/processors/detector.py:230 | StatefulDetectorHandler.evaluate docstring says it returns a list |
| haiku-xhigh | test-debt | CONCERN | tests/sentry/workflow_engine/processors/test_detector.py:244-275 | Occurrence assertions are vacuous and the value is never checked |
| haiku | test-debt | CONCERN | tests/sentry/workflow_engine/processors/test_detector.py\#TestEvaluate.test_results_on_change | Test fixtures pass a value that does not match the evaluated data |
