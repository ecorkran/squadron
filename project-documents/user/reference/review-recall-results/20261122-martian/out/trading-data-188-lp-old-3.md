## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 15 findings | $0.3679 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0231 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 4 findings | $0.0005 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | FAIL | src/manta_trading/api_server/routes/kalshi_timeseries.py:125-126 | Up to 75,000 rows are built and JSON-encoded on the event loop |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/api_server/routes/gaps.py:54-71 | Window helpers are duplicated in `gaps.py` |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:5-9 | Module docstring says a new column is served without an edit; that is false |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/constants.py:1304-1307 | The constants doc's response-size figure contradicts the load test |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/routes/kalshi_timeseries.py:82-86 | The new response schemas never reach the OpenAPI document |
| haiku-xhigh | test-debt | CONCERN | test/unit/api_server/test_kalshi_timeseries.py:196 | A test named "released before the refusal" cannot fail on ordering |
| haiku-xhigh | test-debt | CONCERN | test/load/test_188_kalshi_api_nfr.py:241 | The load-tier candle test asserts size only, and two others check function only |
| haiku-xhigh | test-debt | CONCERN | .github/workflows/ci.yml:1 | No CI job gates the load tier |
