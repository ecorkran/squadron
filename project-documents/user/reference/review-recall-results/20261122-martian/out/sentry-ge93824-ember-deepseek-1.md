## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 9 findings | $0.0347 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 10 findings | $0.0429 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 7 → 5 findings | $0.0009 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | src/sentry/spans/consumers/process/flusher.py:86 | Per-process shard subsets silently multiply the global flush budget |
| muse-ember | performance-resource | CONCERN | src/sentry/spans/consumers/process/flusher.py:301 | Redis memory info is fetched once per shard-group buffer instead of once per submit |
| muse-ember | test-debt | CONCERN | tests/sentry/spans/consumers/process/test_consumer.py | New tests assert implementation internals and contain a no-op sleep |
| deepseek4-flash | test-debt | CONCERN | tests/sentry/spans/consumers/process/test_consumer.py:62 | The added time.sleep in test_basic is a no-op because time.sleep was monkeypatched |
| deepseek4-flash | test-debt | CONCERN | tests/sentry/spans/consumers/process/test_consumer.py:85 | New multi-process behavior is only tested through implementation details and thread mode |
