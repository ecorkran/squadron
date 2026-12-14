## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.0431 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0046 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 3 findings | $0.0008 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | tests/sentry/spans/consumers/process/test_consumer.py:62 | Added sleep in test_basic is a no-op, so the race it was meant to cover remains |
| haiku-xhigh | test-debt | CONCERN | src/sentry/spans/consumers/process/flusher.py:218-259 | Restart and health-check path was rewritten with no test coverage |
| haiku-xhigh | performance-resource | CONCERN | src/sentry/spans/consumers/process/flusher.py:299-303 | Memory check repeats the cluster-wide INFO call once per buffer |
| haiku-xhigh | architectural-decay | CONCERN | src/sentry/spans/consumers/process/flusher.py:127-132 | Dead helper and unreachable guard |
| haiku-xhigh | documentation-drift | CONCERN | src/sentry/spans/consumers/process/flusher.py:30-32 | Defaults disagree, and the docstring describes only one of them |
| haiku | test-debt | CONCERN | tests/sentry/spans/consumers/process/test_consumer.py\#test_basic | Added `time.sleep(0.1)` in test_basic is a no-op because the test patches time.sleep |
