## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.4452 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0143 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 4 findings | $0.0005 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/tick/tick_coverage.py:81 | `_session_row` does sessions × keys of synchronous work inside an async function |
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/tick/status_reads.py:166 | the `raw_counts` join is O(rows × sessions) and cannot use an index |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/data/tick/tick_status_build.py:63 | third copy of the calendar error mapping |
