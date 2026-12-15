## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 15 findings | $0.6072 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0237 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 9 findings | $0.0011 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | test/unit/scripts/test_cutover_304_checks.py:59 | Fixtures encode a payload the CLI never prints |
| haiku-xhigh | test-debt | CONCERN | test/load/manifest_scale_seed.py:57 | The load-test seed still measures the pre-307 want range |
