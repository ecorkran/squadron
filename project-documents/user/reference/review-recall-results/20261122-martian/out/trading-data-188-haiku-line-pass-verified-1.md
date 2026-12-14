## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 20 findings | $0.3224 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0219 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |
| verify haiku-xhigh > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 4 / undecided 0 | $0.0593 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 4 / undecided 0 | $0.1311 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | FAIL | src/manta_trading/api_server/routes/kalshi_timeseries.py:125 | Candle and trade models are built and serialized on the event loop |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:188 | `tape_complete_through` is documented as the newest trade's time but is the sync watermark |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/routes/kalshi_timeseries.py:97 | Unbounded-request docstrings promise every row, but the ceiling refuses them |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/routes/kalshi_timeseries.py:82 | Field descriptions never reach the OpenAPI document |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:5 | The candle docstring claims a new column needs no edit, but the models restate the mapping |
| haiku-xhigh | test-debt | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:163 | Trade re-nesting is positional, and no test checks the values |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/api_server/routes/gaps.py:54 | `gaps.py` keeps its own window helpers under the same names with different values |
| haiku-xhigh | test-debt | CONCERN | test/load/test_188_kalshi_api_nfr.py:241 | The heaviest response path has no latency bound |
| haiku-xhigh | test-debt | CONCERN | test/load/test_188_kalshi_api_nfr.py | The load tier is not gated in CI |
| haiku-xhigh | test-debt | CONCERN | test/load/test_167_data_status_nfr.py:225 | The prod-URL guard scans line by line, so multi-line reads pass |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku | correctness | CONCERN | test/integration/test_kalshi_status.py\#TestEffectiveTapeFloor | `Surface` is used in new integration tests without any import added in this diff | sol-r: The module already imports Surface at top level.; opus-high: Surface` is already imported at the top of `test/integration/test_kalshi_status.py:15` (`from manta_trading.data.kalshi.constants import MarketStatus, Surface`), so there is no NameError. |
| haiku | correctness | CONCERN | src/manta_trading/api_server/routes/bars.py | Trimmed `datetime` import in bars.py may leave remaining references broken | sol-r: The full module has no remaining references to datetime, time, or UTC.; opus-high: bars.py` has no remaining references to `datetime`, `time` or `UTC`, so trimming the import breaks nothing. |
| haiku | type-contract-debt | CONCERN | test/integration/test_kalshi_serving.py\#TestTapeFiltered.test_agrees_with_the_sql_predicate | `psycopg.sql` is accessed as an attribute without importing the submodule | sol-r: The imported selection module explicitly imports psycopg.sql before the test uses it.; opus-high: psycopg.sql` is already loaded at runtime when `psycopg` is imported (the file also imports `trades_filter_sql`, whose module uses `sql`), so the test runs; a possible pyright complaint is a style or tooling point, not a behavior defect. |
| haiku | correctness | CONCERN | test/load/test_188_kalshi_api_nfr.py\#_RecordingCursor.execute | `_RecordingCursor` renders non-parameterised queries with `str()`, which does not produce SQL | sol-r: All current trade queries supply parameters, so the fallback causes no demonstrated behavioral failure.; opus-high: every trade query passes a ticker param and goes through `mogrify`, and the repr of a `Composed` still contains the `count(*)` and `kalshi.trades` text, so the misclassification is hypothetical and not a current defect. |
