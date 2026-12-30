## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 10 findings | $0.0302 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 12 findings | $0.0191 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 11 → 8 findings | $0.0025 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | FAIL | src/sentry/remote_subscriptions/consumers/queue_consumer.py:185 | Unbounded queues remove backpressure and risk OOM |
| muse-ember | architectural-decay | CONCERN | src/sentry/remote_subscriptions/consumers/queue_consumer.py:270-291 | Background commit thread bypasses Arroyo commit pipeline |
| muse-ember | performance-resource | CONCERN | src/sentry/remote_subscriptions/consumers/queue_consumer.py:67-98 | OffsetTracker scans and retained state grow with backlog, stalls, and commit failures |
| muse-ember | documentation-drift | CONCERN | src/sentry/remote_subscriptions/consumers/queue_consumer.py:198-202 | Python hash() queue assignment is process-randomized and mislabeled consistent hashing |
| muse-ember | test-debt | CONCERN | tests/sentry/uptime/consumers/test_results_consumer.py:1874 | Tests encode wrong or weak semantics on the critical paths |
| deepseek4-flash | performance-resource | CONCERN | src/sentry/remote_subscriptions/consumers/queue_consumer.py:185 | No backpressure implemented despite the docstring guarantee |
| deepseek4-flash | documentation-drift | CONCERN | src/sentry/remote_subscriptions/consumers/queue_consumer.py:198-202 | `hash()`-based "consistent hashing" is not stable across processes |
| deepseek4-flash | test-debt | FAIL | tests/sentry/uptime/consumers/test_results_consumer.py\#ProcessResultSerialTest.test_thread_queue_parallel_error_handling | `test_thread_queue_parallel_error_handling` asserts the opposite of the implementation and passes only by timing luck |
| deepseek4-flash | test-debt | CONCERN | tests/sentry/remote_subscriptions/consumers/test_queue_consumer.py\#TestFixedQueuePool.test_different_groups_distributed | Thread/queue unit tests are racy and depend on hash distribution |
| deepseek4-flash | test-debt | CONCERN | tests/sentry/uptime/consumers/test_results_consumer.py\#ProcessResultThreadQueueParallelKafkaTest.test_thread_queue_parallel_kafka_offset_commit | Integration test relies on private arroyo APIs and fixed sleeps |
