## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 16 findings | $0.3243 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0136 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 2 → 2 findings | $0.0004 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | FAIL | src/manta_trading/api_server/routes/kalshi_timeseries.py:125-126 | Ceiling-sized responses are built and serialized on the event loop |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:188-193 | `tape_complete_through` is documented as the newest stored trade, but the value is the tape watermark |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/api_server/routes/gaps.py:54-71 | Window and admission helpers are duplicated, and one name now means two things |
| haiku-xhigh | test-debt | CONCERN | test/load/test_188_kalshi_api_nfr.py | The load tier runs only by hand, so CI never gates it |
| haiku | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py\#TradesResponse | `TradesResponse.tape_complete_through` is documented as the newest stored trade, but the reader returns the trades watermark |
