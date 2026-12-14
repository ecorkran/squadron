## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.1306 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0106 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | tests/sentry/uptime/consumers/test_results_consumer.py:1922 | Error-handling test asserts the opposite of its docstring |
| haiku-xhigh | test-debt | CONCERN | tests/sentry/uptime/consumers/test_results_consumer.py:2122 | Kafka integration test has a conditional assertion, a dead override, and private-API use |
| haiku | test-debt | CONCERN | tests/sentry/uptime/consumers/test_results_consumer.py\#ProcessResultSerialTest.test_thread_queue_parallel_error_handling | Error-handling test asserts no commit, contradicting its docstring that errors must not block commits |
