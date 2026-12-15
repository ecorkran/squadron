## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.3252 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0229 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | FAIL | src/manta_trading/api_server/routes/kalshi_timeseries.py:123-126 | Ceiling-sized Kalshi responses are built and serialized on the event loop |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:188-193 | Trades `tape_complete_through` is documented as the newest stored trade, but it is the sync watermark |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:76-99 | The candle model's "served without an edit" claim is false, and the column count is wrong |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/api_server/routes/gaps.py:54-71 | `gaps.py` keeps a third copy of the window helpers, with different end semantics |
| haiku-xhigh | test-debt | CONCERN | test/load/test_188_kalshi_api_nfr.py\#test_concurrent_market_detail_requests | The load tier cannot show event-loop starvation on the heavy path |
| haiku-xhigh | test-debt | CONCERN | .github/workflows/ci.yml | Load tests are not CI-gated |
| haiku | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py\#TradesResponse | `TradesResponse.tape_complete_through` is described as the newest stored trade, but the code reports the trades sync watermark |
