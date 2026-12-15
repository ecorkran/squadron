## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.3627 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0131 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 3 findings | $0.0005 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | FAIL | src/manta_trading/api_server/routes/kalshi_timeseries.py:125-126 | Ceiling-sized responses are built and serialized on the event loop |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:188-193 | Trades `tape_complete_through` is documented as the newest stored trade |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:5-9 | The "neither direction restates the other" claim is false, and `_CANDLE_OBJECTS` is dead |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/api_server/routes/gaps.py:54-71 | Day-boundary helpers are duplicated in `gaps.py`, against `windows.py`'s own rule |
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/kalshi/serve_timeseries.py:203-212 | The count-first guard is unmeasured at production scale and is not a hard bound |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/routes/kalshi_timeseries.py:82-86 | Time-series response models never reach OpenAPI |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/routes/kalshi_timeseries.py:97-98 | Route docstrings promise every stored row for unbounded requests |
| haiku | documentation-drift | CONCERN | src/manta_trading/api_server/routes/windows.py\#_as_utc | `_as_utc` and `resolve_window` promise UTC bounds but pass non-UTC offsets through unchanged |
