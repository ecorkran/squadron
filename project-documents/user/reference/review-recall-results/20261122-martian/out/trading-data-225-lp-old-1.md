## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.3643 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.0097 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 8 → 8 findings | $0.0009 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/cli/commands/tick_store_cmds.py:47 | The ingest epilog says exit 4 for an unreachable tick database, but the code exits 1 |
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/tick/tick_coverage.py:81 | Coverage rescans every key for every session, on the event loop |
