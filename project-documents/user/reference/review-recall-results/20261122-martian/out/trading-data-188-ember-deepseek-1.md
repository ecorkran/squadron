## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 7 findings | $0.0599 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 8 findings | $0.0316 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0007 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:188 | `tape_complete_through` is documented as the newest trade, but serves the watermark |
| muse-ember | architectural-decay | CONCERN | src/manta_trading/data/kalshi/serve_timeseries.py:203 | Shared route/reader helpers duplicated, catalog join re-spelled |
| deepseek4-flash | architectural-decay | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:58 | `_CANDLE_OBJECTS` values are dead — the mapping's model classes are never used |
| deepseek4-flash | test-debt | CONCERN | test/load/test_188_kalshi_api_nfr.py:167 | The "refusal issues no row fetch" assertion can pass vacuously — the recording cursor never reaches later pool connections |
