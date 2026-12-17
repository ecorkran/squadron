## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 7 findings | $0.0469 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 7 findings | $0.0389 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 7 → 6 findings | $0.0009 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| deepseek4-flash | test-debt | CONCERN | tests/cli_harness.py\#cli_environment | `cli_environment` writes a stub `sq` as a side effect and changes `sq --version` capture for every CLI test |
