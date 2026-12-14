## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.3467 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0149 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 5 findings | $0.0006 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 3 / disputed 1 / undecided 0 | $0.0569 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.1905 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0049 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0220 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/tick/tick_coverage.py:75-91 | Per-session assembly is quadratic and runs on the event loop |
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/tick/status_reads.py:166-172 | Raw-count join is a non-equi nested loop, with no timing evidence |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | error-handling-observability | CONCERN | src/manta_trading/data/tick/tick_status_build.py:68-73 | An unreachable calendar database escapes as an unmapped exception | sol-r: psycopg_pool.PoolTimeout subclasses psycopg.OperationalError, so the existing handler maps it to TickCalendarError and exit 4.; opus-high: in psycopg_pool, `PoolTimeout` is a subclass of `psycopg.OperationalError` (`class PoolTimeout(e.OperationalError)`), so the existing `except psycopg.OperationalError` in `calendar_sessions` already catches it, wraps it as `TickCalendarError`, and it exits 4. |
| haiku | correctness | CONCERN | src/manta_trading/data/tick/ingest_plan.py:24 | `ingest_plan.py` drops `datetime`, `time` and `UTC` imports that may still be used elsewhere in the module | sol-r: The full module has no remaining references to `datetime`, `time`, or `UTC`; midnight construction uses imported `utc_midnight`.; opus-high: Searching `ingest_plan.py` finds no remaining code uses of `datetime`, `time` or `UTC`, so there is no `NameError`; the only hits are words in the docstring. |
