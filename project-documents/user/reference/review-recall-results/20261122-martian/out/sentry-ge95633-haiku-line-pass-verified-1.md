## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.0944 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0107 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 5 findings | $0.0006 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 1 / undecided 0 | $0.0231 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0907 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0204 |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/sentry/remote_subscriptions/consumers/queue_consumer.py:254 | Class docstring promises commits only after successful processing |
| haiku-xhigh | test-debt | CONCERN | tests/sentry/uptime/consumers/test_results_consumer.py:1922 | Error-handling test passes when nothing is committed |
| haiku-xhigh | test-debt | CONCERN | tests/sentry/uptime/consumers/test_results_consumer.py:1926-1985 | Offset-gap tests assert timing, not the behavior they name |
| haiku-xhigh | test-debt | CONCERN | tests/sentry/remote_subscriptions/consumers/test_queue_consumer.py:200 | Racy assertion right after submission |
| haiku | test-debt | CONCERN | tests/sentry/uptime/consumers/test_results_consumer.py\#test_thread_queue_parallel_error_handling | Error-handling test asserts no commit happens, contradicting its name that errors don't block commits |
