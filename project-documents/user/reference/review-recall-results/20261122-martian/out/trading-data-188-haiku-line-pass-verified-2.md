## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $0.6346 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 8 findings | $0.0142 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 6 findings | $0.0007 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 2 / undecided 0 | $0.0285 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 2 / undecided 0 | $0.0876 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 4 / undecided 0 | $0.0341 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 4 / undecided 0 | $0.0647 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | FAIL | src/manta_trading/api_server/routes/kalshi_timeseries.py:123-126 | Ceiling-sized candle and trade responses are built and serialized on the event loop |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/data/kalshi/serve_timeseries.py:203-212 | Two copies of the count-and-predicate machinery in the data layer |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:5-9 | Models docstring says a new column is served without an edit, which the code does not do |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/routes/kalshi_timeseries.py:82-86 | The new routes' response models never reach the published OpenAPI document |
| haiku-xhigh | test-debt | CONCERN | test/load/test_167_data_status_nfr.py:214-233 | The production-URL guard the new tier relies on is not multiline-aware |
| haiku-xhigh | test-debt | CONCERN | .github/workflows/ci.yml:3-18 | The load tier is not gated by CI, and this slice adds more ungated code |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | correctness | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:162-175 | Trade fields are mapped by position, so a reordering silently swaps them | sol-r: The positional mapping matches the current SELECT order; corruption requires a hypothetical future code change.; opus-high: from_row` indices currently match `TRADE_COLUMNS` order exactly (created_time, trade_id, count_fp, yes/no price, sides, is_block_trade), so the claim is only a hypothetical future reordering, not a present behavior defect. |
| haiku-xhigh | consistency-rot | CONCERN | src/manta_trading/api_server/routes/gaps.py:54-71 | The day-boundary convention is not single-sourced, despite the windows docstring | sol-r: The helpers implement correct bounds for different predicates, and duplication is not a behavior defect.; opus-high: routes/gaps.py` was not touched by the change, the finding itself concedes the behavior is correct, and the rest is a code-structure/duplication point. |
| haiku | correctness | CONCERN | test/integration/test_kalshi_status.py\#test_older_historical_watermark_wins | `Surface` and `HISTORICAL_TRADES_FLOOR` may be undefined in the new `TestEffectiveTapeFloor` tests | sol-r: All cited names are defined at module scope or imported locally before use.; opus-high: Surface` is imported at module scope (line 15), `DAY` and `_seed_trade_status` are defined at lines 279/292, and `HISTORICAL_TRADES_FLOOR` is imported locally, so no `NameError` can happen. |
| haiku | correctness | CONCERN | test/integration/kalshi_helpers.py | Removed `kalshi_helpers` symbols may still have importers | sol-r: All remaining helper importers use the new module, and psycopg and Any remain in use.; opus-high: Nothing else imports `ensure_timescaledb` or `apply_kalshi_track` from `kalshi_helpers`, and `kalshi_helpers.py` still uses `psycopg` and `Any`. |
| haiku | correctness | CONCERN | src/manta_trading/api_server/models/kalshi_catalog.py | `models/kalshi.py` rename may have stale importers outside the diff | sol-r: No stale executable imports remain; the only old module reference is in documentation.; opus-high: No code anywhere still imports `manta_trading.api_server.models.kalshi`; only documentation prose mentions it. |
| haiku | correctness | CONCERN | src/manta_trading/api_server/routes/bars.py:6 | `bars.py` import trimming may have removed names still in use | sol-r: The complete file has no remaining uses of UTC, datetime, or time.; opus-high: bars.py` no longer uses `datetime`, `time` or `UTC` anywhere, so trimming the import left no undefined names. |
