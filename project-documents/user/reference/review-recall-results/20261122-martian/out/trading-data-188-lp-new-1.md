## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.4063 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0129 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0006 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | FAIL | src/manta_trading/api_server/routes/kalshi_timeseries.py:125-126 | Ceiling-sized candle and trade responses are built and encoded on the event loop |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:188-193 | `tape_complete_through` is documented as the newest stored trade, but it is the watermark |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/routes/kalshi_timeseries.py:82-86 | The D5 fields and both response shapes are absent from the published OpenAPI |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/api_server/routes/kalshi_timeseries.py:59-79 | Helpers are duplicated across the API and data layers, including one copy that contradicts `windows.py` |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:56-62 | `_CANDLE_OBJECTS` is never read, and the docstring's "served without an edit" claim is false |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/data/kalshi/serve_timeseries.py:147-166 | `tape_filtered`'s docstring says the membership test is not re-spelled, but the body re-spells it |
| haiku-xhigh | test-debt | CONCERN | test/load/test_188_kalshi_api_nfr.py:322-345 | No test checks a served value end to end, and no test puts a ceiling-sized response under concurrency |
| haiku | performance-resource | FAIL | src/manta_trading/api_server/routes/kalshi_timeseries.py\#get_candlesticks | Admission-sized Kalshi responses are built and serialized on the event loop |
