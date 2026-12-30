## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 9 findings | $0.0337 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0048 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 3 findings | $0.0005 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0215 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | tests/sentry/spans/consumers/process/test_consumer.py:61-62 | Added sleep in `test_basic` is a no-op |
| haiku-xhigh | test-debt | CONCERN | tests/sentry/spans/consumers/process/test_consumer.py:113-121 | Multi-shard and restart behavior has no real test coverage |
| haiku-xhigh | documentation-drift | CONCERN | src/sentry/spans/consumers/process/flusher.py:30-32 | Class docstring says one process per shard, but the default is one process |
| haiku-xhigh | performance-resource | CONCERN | src/sentry/spans/consumers/process/flusher.py:297-303 | Memory check queries the same cluster once per buffer |
| haiku-xhigh | architectural-decay | CONCERN | src/sentry/spans/consumers/process/flusher.py:127-132 | Dead code in the flusher |
| haiku | test-debt | CONCERN | tests/sentry/spans/consumers/process/test_consumer.py:62 | Test's `time.sleep(0.1)` is a no-op because the test patches `time.sleep` globally |
| haiku | documentation-drift | CONCERN | src/sentry/spans/consumers/process/flusher.py:30-31 | SpanFlusher docstring says one process per shard, which the new code does not do |
