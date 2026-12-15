## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.5965 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0293 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0010 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | scripts/provision_tick_roles.sql:116-125 | The REPLICATION branch of the roles SQL has no runtime test |
| haiku | test-debt | CONCERN | test/unit/test_setup_backup.py\#TestRenderCron.test_hourly_interval | The placeholder check in test_hourly_interval is weakened by an unexplained "@192" exemption |
