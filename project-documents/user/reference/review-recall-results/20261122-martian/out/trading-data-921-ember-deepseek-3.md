## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 11 findings | $0.0476 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 7 findings | $0.0461 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 12 → 9 findings | $0.0015 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | src/manta_trading/data/acquisition/daemon/minute.py:902 | Per-chunk session-bounds query added to the hot path without load coverage |
| deepseek4-flash | other | CONCERN | src/manta_trading/data/gaps/repair_921.py:213 | `--verify`'s new raw-table scan has no statement timeout and is added to an unlimited connection |
