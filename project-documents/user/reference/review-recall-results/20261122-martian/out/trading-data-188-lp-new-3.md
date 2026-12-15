## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.3428 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.0224 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 4 findings | $0.0005 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | FAIL | src/manta_trading/api_server/routes/kalshi_timeseries.py:125 | Model build and serialization run on the event loop for up to 75,000 rows |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:188 | Public `tape_complete_through` description names the wrong value |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/api_server/routes/gaps.py:54 | Window helpers are duplicated, so `windows.py` is not the single home |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/data/kalshi/serve_timeseries.py:166 | Trades filter membership is re-spelled in Python, against the stated single-rendering rule |
| haiku-xhigh | test-debt | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:164 | `TradeRecord.from_row` maps by fixed position, and no test ties the positions to `TRADE_COLUMNS` |
| haiku-xhigh | test-debt | CONCERN | test/load/test_188_kalshi_api_nfr.py:241 | The candle ceiling load test asserts no latency or resource bound |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:7 | The model docstring promises a no-edit path that does not exist |
| haiku | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py\#TradesResponse | `tape_complete_through` is documented as the newest trade, but the code serves the sync watermark |
| haiku | performance-resource | CONCERN | src/manta_trading/api_server/routes/kalshi_timeseries.py\#get_candlesticks | Model construction and serialization of up to 75,000 rows run on the event loop |
