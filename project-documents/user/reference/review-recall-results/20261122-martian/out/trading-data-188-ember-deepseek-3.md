## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 8 findings | $0.0384 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 7 findings | $0.0309 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 2 → 1 findings | $0.0004 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:188 | `tape_complete_through` is described as the newest trade time but actually serves the watermark |
| muse-ember | performance-resource | CONCERN | src/manta_trading/api_server/routes/kalshi_timeseries.py:125 | Ceiling-sized model build and serialization run on the event loop |
| muse-ember | test-debt | CONCERN | test/load/conftest.py:31 | Load-tier prod-URL guard is per-line and cannot see multiline reads |
| deepseek4-flash | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:190 | `tape_complete_through` is documented as "the newest stored trade" — the schema says it explicitly is not |
| deepseek4-flash | architectural-decay | CONCERN | src/manta_trading/api_server/routes/kalshi_timeseries.py:66 | Admission and error helpers are duplicated across route modules, and the reversed-range message is now spelled in three places |
| deepseek4-flash | documentation-drift | CONCERN | src/manta_trading/data/kalshi/serve_timeseries.py:72 | Candle column count is documented as "fourteen" where the table has sixteen value columns |
