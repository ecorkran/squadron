## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.3195 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0086 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/tick/status_reads.py\#raw_counts | The raw scan's cost is unmeasured and likely scales with sessions |
| haiku-xhigh | test-debt | CONCERN | test/load/test_225_tick_ingest_nfr.py | No load-tier test covers the status or coverage read path |
