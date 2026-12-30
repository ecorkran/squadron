## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.4550 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0261 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0008 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | scripts/provision_tick_cluster.sh:81 | Provisioning no longer creates the proof database, but the proof harness and its constant still depend on it |
| haiku | test-debt | CONCERN | test/unit/test_setup_backup.py\#TestRenderCron.test_hourly_interval | A weakened assertion hides any placeholder beginning with `@192` |
