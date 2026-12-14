## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.2624 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0073 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 1 / undecided 0 | $0.0649 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0936 |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/tick/status_reads.py:154-174 | The coverage scan has not been measured, and its cost may scale with sessions times rows |
| haiku-xhigh | test-debt | CONCERN | test/integration/data/test_tick_status_cli.py\#test_an_unreachable_tick_database_exits_4 | Tests are missing for four new branches |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | error-handling-observability | CONCERN | src/manta_trading/data/tick/tick_status_build.py:63-75 | A calendar outage escapes the exit-4 mapping | sol-r: psycopg_pool.PoolTimeout subclasses psycopg.OperationalError, so the existing handler maps calendar pool timeouts to exit 4.; opus-high: psycopg_pool.PoolTimeout` is a subclass of `psycopg.OperationalError`, so `except psycopg.OperationalError` at `tick_status_build.py:70` already catches a pool timeout and maps it to `TickCalendarError`, which exits 4. |
