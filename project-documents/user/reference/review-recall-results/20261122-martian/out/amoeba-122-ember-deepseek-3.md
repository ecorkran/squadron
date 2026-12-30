## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 3 findings | $0.0340 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 5 findings | $0.0314 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 4 findings | $0.0009 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | src/amoeba/runner/tenant.py\#RunnerTenant._tick_project | Recurring unexpected fault returns "worked" forever and hot-loops the host loop |
