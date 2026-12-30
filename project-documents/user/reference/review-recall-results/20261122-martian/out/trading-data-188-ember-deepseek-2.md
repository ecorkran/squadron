## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 5 findings | $0.0215 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 6 findings | $0.0240 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 2 → 1 findings | $0.0004 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | src/manta_trading/api_server/routes/kalshi_timeseries.py:125-126 | Response building and serialization run on the event loop |
| muse-ember | architectural-decay | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:58 | `_CANDLE_OBJECTS` mapping is declared but never used to build the nested models |
| muse-ember | architectural-decay | CONCERN | src/manta_trading/api_server/routes/kalshi_timeseries.py:66 | Admit/not-found helpers duplicated across the two Kalshi route modules |
| muse-ember | documentation-drift | CONCERN | src/manta_trading/api_server/routes/windows.py:38 | `resolve_window` promises UTC normalization it does not perform |
| deepseek4-flash | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:188 | `tape_complete_through` description states the opposite of what the field carries |
| deepseek4-flash | performance-resource | CONCERN | src/manta_trading/api_server/routes/kalshi_timeseries.py:125-126 | Ceiling-sized model build and encoding run on the event loop |
| deepseek4-flash | test-debt | CONCERN | test/load/test_188_kalshi_api_nfr.py\#test_concurrent_market_detail_requests | Pool-contention load assertion uses the median instead of the tail |
