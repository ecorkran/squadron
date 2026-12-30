## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 3 findings | $0.0105 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 4 findings | $0.0187 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 2 → 1 findings | $0.0004 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | tests/sentry/workflow_engine/processors/test_detector.py:190 | Occurrence tests reuse the mock builder as the expected value, masking wrong arguments |
| deepseek4-flash | documentation-drift | CONCERN | src/sentry/workflow_engine/processors/detector.py:230 | Stale docstring on `StatefulDetectorHandler.evaluate` |
| deepseek4-flash | test-debt | CONCERN | tests/sentry/workflow_engine/processors/test_detector.py:244-280 | Occurrence assertions are effectively vacuous: expected values are produced by the same helper with a constant id |
