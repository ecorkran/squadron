## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.4181 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0117 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 8 → 8 findings | $0.0011 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 3 / disputed 1 / undecided 0 | $0.0703 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.1240 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 4 / undecided 0 | $0.0328 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 4 / undecided 0 | $0.1574 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/tick/status_reads.py:166-173 | The raw-count join has no usable index and no plan evidence |
| haiku-xhigh | test-debt | CONCERN | test/integration/data/test_tick_status_build.py\#test_status_buckets_contracts_and_json | No integration test covers a configured tier or a foreign-shape raw row |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | error-handling-observability | CONCERN | src/manta_trading/data/tick/tick_status_build.py:63-75 | An unreachable calendar database is probably not mapped to exit 4 | sol-r: psycopg_pool.PoolTimeout subclasses psycopg.OperationalError, which both calendar handlers already catch.; opus-high: TradingCalendar` builds a `psycopg_pool.ConnectionPool` (trading_calendar.py:154), and that library's `PoolTimeout` subclasses `psycopg.OperationalError`, so `calendar_sessions`'s `except psycopg.OperationalError` at tick_status_build.py:70 already catches the timeout and maps it to exit 4. |
| haiku | correctness | CONCERN | src/manta_trading/data/tick/tick_status_build.py\#calendar_sessions | Calendar outage may map to the preflight exit code instead of the storage exit code the READ_EPILOG promises | sol-r: exit_code_for` explicitly maps `TickCalendarError` to storage exit code 4.; opus-high: exit_code_for` in `tick_exit.py:54-57` maps `TickCalendarError` to `EXIT_STORAGE`, not to the preflight code, so a calendar outage exits with the storage code as the epilog says. |
| haiku | correctness | CONCERN | src/manta_trading/data/tick/ingest_plan.py:24 | Removed `datetime`, `time` and `UTC` imports may leave dangling references in ingest_plan | sol-r: The complete `ingest_plan.py` contains no remaining references to the removed datetime names.; opus-high: after the change, `ingest_plan.py` uses `datetime`, `time` and `UTC` nowhere; the only "time" match is the word in a docstring. |
| haiku | correctness | CONCERN | src/manta_trading/data/tick/session_days.py:33 | `_utc_midnight` was renamed to public `utc_midnight`; any remaining private importers will break | sol-r: Repository search finds no remaining importers or references to `_utc_midnight`.; opus-high: a repository-wide search finds no remaining reference to `_utc_midnight`. |
| haiku | correctness | CONCERN | test/integration/data/test_tick_ingest_worker.py:42 | `_seed` now passes `provider_record_count=None` explicitly, which may override a non-None default | sol-r: seed_tier_unit` already defaults to `None`, computes the count identically, and all `_seed` callers use supported arguments.; opus-high: seed_tier_unit` already defaults `provider_record_count` to `None`, and every `_seed` caller passes either nothing or `provider_record_count` only. |
