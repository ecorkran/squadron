## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 15 findings | $0.4151 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0178 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 11 → 11 findings | $0.0023 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | dependency-config-debt | CONCERN | scripts/cutover_921_minute_sessions.py:96-100 | The sudoers header says every command is covered, but the repair call is not |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/data/acquisition/daemon/minute.py:60-63 | The daemon now imports a slice-921 repair module |
| haiku-xhigh | documentation-drift | CONCERN | deploy/systemd/mt-minute-pass.timer:6-8 | The timer comment's 30-minute stagger no longer holds |
| haiku | documentation-drift | CONCERN | deploy/systemd/mt-minute-pass.timer:7-8 | Minute-pass timer comment still says it is staggered 30 minutes behind the daily pass |
