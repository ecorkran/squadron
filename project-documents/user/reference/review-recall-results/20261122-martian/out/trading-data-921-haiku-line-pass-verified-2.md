## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 18 findings | $0.4625 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0119 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 12 → 11 findings | $0.0012 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 4 / disputed 2 / undecided 0 | $0.0661 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 2 / undecided 0 | $0.0443 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 1 / undecided 0 | $0.0592 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.1882 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/data/gaps/repair_921.py\#cagg_freshness_for_session | The freshness probe re-implements the cagg freshness contract |
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/acquisition/daemon/minute.py:905 | A session that stays empty keeps its chunk PARTIAL, and seeds erase the retry count |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/constants.py\#MINUTE_PASS_FIRING_TIMES_UTC | The 04:05 UTC firing rationale holds only in summer time |
| haiku-xhigh | dependency-config-debt | CONCERN | pyproject.toml | No strict pyright configuration |
| haiku-xhigh | test-debt | CONCERN | src/manta_trading/data/acquisition/daemon/minute.py\#_do_minute_symbol | The changed daemon path has no load-tier coverage |
| haiku | documentation-drift | CONCERN | src/manta_trading/data/acquisition/daemon/minute.py\#_do_minute_symbol | Judgement log says "none inside" when only some sessions are empty |
| haiku | performance-resource | CONCERN | src/manta_trading/data/acquisition/daemon/minute.py\#_do_minute_symbol | A second database connection and a session-bounds query run for every chunk, even when the judgement returns early |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | type-contract-debt | CONCERN | src/manta_trading/data/acquisition/daemon/minute_sessions.py:26 | New signatures use bare generics and untyped provider payloads | sol-r: Bare generics and absent payload models are typing and structure concerns without a demonstrated behavior defect.; opus-high: The bare `dict` annotations and missing Pydantic parsing are true, but they are typing and style points; `bar_timestamp` already handles bad payloads by returning None, so no behavior defect is shown. |
| haiku-xhigh | consistency-rot | CONCERN | scripts/cutover_921_minute_sessions.py:45 | New imports break the ruff `I` ordering | sol-r: Import ordering is a style violation, not a behavior defect.; opus-high: The import order really is out of isort order (`NOTES_DIR, fire_unit_until, start_log, CutoverError, fire_unit`), but lint ordering is style and does not change behavior. |
| haiku | correctness | CONCERN | src/manta_trading/data/gaps/repair_921.py\#cagg_freshness_for_session | The cagg freshness probe may match no job row and report permanent WAIT | sol-r: TimescaleDB exposes the continuous aggregate’s view name for refresh-policy jobs, so the predicate targets the correct name.; opus-high: The claim is wrong. In TimescaleDB, `timescaledb_information.jobs.hypertable_name` gives the cagg's view name for refresh policies, not the `_materialized_hypertable_*` name. The repo already relies on that same predicate in several places (`cagg_freshness.py:80`, `cagg_repair.py:141`, `rechunk.py:232`, and the migration that checks `minute_4hour_ohlcv` at `minute.py:1662`), so the probe matches the job row. |
