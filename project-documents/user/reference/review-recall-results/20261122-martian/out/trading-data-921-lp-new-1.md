## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $0.5055 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0212 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 13 → 12 findings | $0.0025 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | dependency-config-debt | CONCERN | scripts/cutover_921_minute_sessions.py:96 | The sudoers rule does not cover every command the scripts run, and the install path is derived differently |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/data/gaps/repair_921.py\#cagg_freshness_for_session | The probe re-implements `cagg_freshness`'s job read and drops its `-infinity` guard |
| haiku-xhigh | documentation-drift | CONCERN | deploy/systemd/mt-minute-pass.timer:6 | The minute-timer comment still claims a 30-minute stagger behind the daily pass |
| haiku-xhigh | test-debt | CONCERN | src/manta_trading/cli/commands/minute_session_mass.py\#check_minute_session_mass | No regression test for the timezone-label fix |
