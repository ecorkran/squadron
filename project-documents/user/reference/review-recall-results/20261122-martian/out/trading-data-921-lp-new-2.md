## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.5382 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 9 findings | $0.0119 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 11 → 10 findings | $0.0012 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/data/acquisition/daemon/minute.py:59-63 | The daemon's trailing seed imports from the one-off repair module |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/data/gaps/repair_921.py:203 | The cagg freshness probe duplicates `cagg_freshness.py`, drops its diagnosis, and can crash on a never-run policy |
| haiku-xhigh | documentation-drift | CONCERN | deploy/systemd/mt-minute-pass.timer:6-7 | The timer comment is stale |
| haiku-xhigh | other | CONCERN | scripts/cutover_921_minute_sessions.py:45-58 | Import order violates ruff's isort rule in four files |
| haiku | dependency-config-debt | CONCERN | scripts/cutover_common.py\#install | Installer path in the script and in sudoers may not match |
| haiku | performance-resource | CONCERN | src/manta_trading/data/acquisition/daemon/minute.py\#_do_minute_symbol | Nested pool connection inside an open connection |
| haiku | documentation-drift | CONCERN | deploy/systemd/mt-minute-pass.timer:6-7 | Timer comment claims a 30-minute stagger that no longer holds |
