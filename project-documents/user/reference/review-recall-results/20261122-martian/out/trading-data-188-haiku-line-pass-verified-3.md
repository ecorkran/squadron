## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $0.3047 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0136 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 1 / undecided 0 | $0.0314 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0551 |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | FAIL | src/manta_trading/api_server/routes/kalshi_timeseries.py:123-126 | Ceiling-sized responses are built and serialized on the event loop |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:188-193 | Trades `tape_complete_through` is documented as the newest stored trade, but it is the sync watermark |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:5-9 | The candle mapping docstring says a new column needs no edit, which is false |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/api_server/routes/gaps.py:54-71 | The window convention is still derived in three places, although `windows.py` says it lives in one |
| haiku-xhigh | test-debt | CONCERN | test/load/test_188_kalshi_api_nfr.py\#test_candles_at_the_admission_ceiling_records_its_response_size | The candle-size test asserts only a row count, so the byte size is never bounded |
| haiku-xhigh | test-debt | CONCERN | test/load/test_188_kalshi_api_nfr.py:43-46 | The load tier is not gated in CI |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/constants.py:1304-1306 | The constants docstring gives 8–10 MB for bars, but the load test records 11.58 MB measured |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | consistency-rot | CONCERN | src/manta_trading/data/kalshi/serve_timeseries.py:147-166 | `tape_filtered` re-spells the membership test that its docstring says is shared | sol-r: The Python membership test matches the SQL predicate; duplication and misleading documentation are not behavior defects.; opus-high: The Python check `(category or "") in bound` gives the same result as the SQL `COALESCE(s.category, '') = ANY(...)` for every input, so nothing behaves wrongly today; the complaint is about a misleading docstring and the risk of the two drifting later, not a defect. |
