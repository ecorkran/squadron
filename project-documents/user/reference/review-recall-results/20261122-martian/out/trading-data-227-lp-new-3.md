## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 9 findings | $0.7192 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0289 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 6 findings | $0.0007 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | scripts/provision_tick_roles.sql:116 | The REPLICATION grant has no behavioral test |
| haiku | test-debt | CONCERN | test/unit/test_cutover_227.py\#test_tick_commands_extracted_from_the_rendered_file | Test asserts a condition that is always true |
| haiku | test-debt | CONCERN | test/unit/test_setup_backup.py\#TestRenderCron.test_hourly_interval | Test exempts an arbitrary `@192` substring from the placeholder check |
