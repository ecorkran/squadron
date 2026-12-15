## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 20 findings | $0.4900 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0090 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 11 → 10 findings | $0.0010 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | dependency-config-debt | CONCERN | deploy/sudoers.d/manta-ops:13 | Sudoers omits the repair command the cutover runs |
| haiku-xhigh | dependency-config-debt | CONCERN | scripts/cutover_common.py:132-135 | Installer path in sudoers does not match where the code resolves it |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/data/gaps/repair_921.py:182-222 | New freshness probe duplicates an existing one and drops its guards |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/constants.py:150-163 | DST-dependent rationale for the 04:05 firing, and a stale stagger comment |
| haiku | dependency-config-debt | CONCERN | scripts/cutover_common.py\#install | The sudoers rule hardcodes a path that the code now resolves relative to `__file__` |
