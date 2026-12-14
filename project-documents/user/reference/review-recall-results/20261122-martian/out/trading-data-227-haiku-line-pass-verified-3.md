## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.4522 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.0213 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 5 findings | $0.0012 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 0 / undecided 0 | $0.0285 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0209 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0958 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | test/unit/test_cutover_227.py:194 | The tests miss the re-run path and the report-on-failure guarantee |
| haiku | test-debt | CONCERN | test/unit/test_cutover_227.py\#test_tick_commands_extracted_from_the_rendered_file | Vacuous assertion in the tick-command extraction test |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku | correctness | CONCERN | unverified | Removed variables may still be referenced in unshown code | sol-r: Both complete scripts use defined replacement variables; no remaining reference to a removed variable causes the alleged abort.; opus-high: Grepping both full files finds no remaining use of the removed names. `setup-backup.sh` now uses `PG_CONF_ROOT`, `WAL_DIR_MODE`, the per-cluster `WAL_DIR`, `PGDATA_OF` and `HOST_SUBDIRS`, and `provision_tick_cluster.sh` uses `CREATED_DATABASES` and `HBA_DATABASES`, so nothing trips `set -u`. |
