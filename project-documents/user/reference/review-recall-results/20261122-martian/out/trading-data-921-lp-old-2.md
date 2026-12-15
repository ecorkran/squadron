## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 16 findings | $0.5485 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0128 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 9 findings | $0.0022 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | dependency-config-debt | CONCERN | scripts/cutover_921_minute_sessions.py:93-105 | The sudoers rule omits the repair command the cutover runs on every check and verify |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/constants.py:159-165 | The firing-time rationale is EDT-only; in standard time the 04:05 firing leaves about five minutes |
| haiku-xhigh | documentation-drift | CONCERN | deploy/systemd/mt-minute-pass.timer:2 | Timer comment and description claim a 30-minute stagger that no longer exists |
| haiku-xhigh | test-debt | CONCERN | src/manta_trading/data/acquisition/daemon/minute.py:901-904 | No load test covers the new daemon hot path |
