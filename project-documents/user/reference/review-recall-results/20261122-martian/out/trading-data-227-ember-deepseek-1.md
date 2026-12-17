## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 4 findings | $0.0397 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 6 findings | $0.0688 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 5 findings | $0.0011 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | test/unit/test_provision_tick_lib.py:233 | New tests assert script text instead of behavior, and the cutover's failure paths are largely untested |
| deepseek4-flash | test-debt | CONCERN | test/unit/test_provision_tick_lib.py:233 | Several new tests assert implementation text rather than behaviour, one assertion is vacuous, and apply mode is untested |
