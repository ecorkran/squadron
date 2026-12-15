## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.4614 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0120 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 13 → 13 findings | $0.0023 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/data/acquisition/daemon/minute.py:60-63 | The production daemon imports from the slice-921 repair module |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/data/gaps/repair_921.py:198-208 | The new freshness probe duplicates an existing one and drops its `-infinity` guard |
| haiku-xhigh | dependency-config-debt | CONCERN | deploy/sudoers.d/manta-ops:13 | The sudoers rule does not cover the repair call the cutover makes |
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/constants.py:161-165 | Timing comments are wrong for standard time, and the stagger claim is stale |
| haiku | documentation-drift | CONCERN | deploy/systemd/mt-minute-pass.timer:7-8 | Minute-pass timer comment now contradicts its schedule |
