## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.5605 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0187 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 4 findings | $0.0005 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | deploy/setup-backup.sh:231-235 | Operator text says the tick arm file is created by hand |
| haiku-xhigh | test-debt | CONCERN | test/unit/test_cutover_227.py:101 | A test assertion can never fail |
| haiku-xhigh | test-debt | CONCERN | test/unit/test_setup_backup.py:777 | An unexplained exemption weakens the stray-`@` check |
| haiku | test-debt | CONCERN | test/unit/test_cutover_227.py\#test_tick_commands_extracted_from_the_rendered_file | Vacuous assertion in the tick-command extraction test |
| haiku | test-debt | CONCERN | test/unit/test_setup_backup.py\#TestRenderCron.test_hourly_interval | Placeholder-leak guard weakened by a special-case string replace |
