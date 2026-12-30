## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 9 findings | $0.0467 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 9 findings | $0.0175 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 11 → 8 findings | $0.0016 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | src/sentry/testutils/factories.py\#_set_sample_rate_from_error_sampling | Test factory fabricates sample_rate, bypassing production ingestion gating and swallowing errors |
| muse-ember | test-debt | CONCERN | tests/sentry/api/helpers/test_error_upsampling.py\#ErrorUpsamplingTest | Tests assert private helpers and miss the critical integration paths |
| deepseek4-flash | architectural-decay | CONCERN | src/sentry/api/helpers/error_upsampling.py:67-74 | Eligibility cache has dead invalidation, an unused parameter, and a self-contradicting docstring |
| deepseek4-flash | architectural-decay | CONCERN | src/sentry/api/endpoints/organization_events_stats.py:220-297 | Three duplicated transformation blocks, a no-op alias, and dead RPC branch |
| deepseek4-flash | test-debt | CONCERN | tests/sentry/api/helpers/test_error_upsampling.py:15-101 | New tests do not exercise the entry point, cache, or real ingestion path |
