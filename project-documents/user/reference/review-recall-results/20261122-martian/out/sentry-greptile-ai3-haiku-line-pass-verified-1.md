## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $0.0462 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0055 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 1 / undecided 0 | $0.1514 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0686 |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | src/sentry/api/endpoints/organization_events_stats.py:229-272 | The top-N, dashboard-split, RPC, and errors-dataset paths have no tests |
| haiku-xhigh | test-debt | CONCERN | src/sentry/testutils/factories.py:344-356 | The test seed helper diverges from production sample-rate derivation |
| haiku-xhigh | architectural-decay | CONCERN | src/sentry/api/helpers/error_upsampling.py:67-74 | `invalidate_upsampling_cache` is dead code, and the 60-second cache has no invalidation |
| haiku-xhigh | documentation-drift | CONCERN | src/sentry/api/helpers/error_upsampling.py:50-53 | Docstrings and comments contradict the caching behavior |
| haiku-xhigh | other | CONCERN | src/sentry/search/events/datasets/discover.py:1041-1052 | `upsampled_count` is exposed as a public Discover function, not a private helper |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | correctness | CONCERN | src/sentry/api/helpers/error_upsampling.py:85-86 | The `sample_weight` schema invariant is unverified and contradicted by producer code in this repo | sol-r: Missing producer sample rates do not establish Snuba’s weight defaults, and truncation alone does not prove an incorrect count.; opus-high: The defect isn't established: the finding admits it can't show how Snuba stores `sample_weight` for events without a sample rate, and if it defaults to 1 the count stays correct. Truncating an upsampled estimate with `toInt64` is a rounding choice, and the fix it asks for is documentation and a test, not a code correction. |
