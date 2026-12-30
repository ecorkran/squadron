## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 6 findings | $0.0445 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 3 findings | $0.0249 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | FAIL | src/amoeba/runner/observe.py\#RunObserver.observe | Shared observer state is pruned per project, defeating the run poll interval |
| muse-ember | performance-resource | CONCERN | src/amoeba/runner/tenant.py\#RunnerTenant._tick_project | Persistent unexpected fault makes the tenant report work forever and spin the loop |
| muse-ember | test-debt | CONCERN | tests/load | No load-tier coverage for the Runner's subprocess tick paths under realistic multi-project load |
| deepseek4-flash | performance-resource | CONCERN | src/amoeba/runner/observe.py\#RunObserver.observe | Shared RunObserver prunes per-project state, disabling the poll interval for every project after the first |
