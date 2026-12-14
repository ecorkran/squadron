## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.5278 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0186 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 9 findings | $0.0011 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 4 / disputed 2 / undecided 0 | $0.1290 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 1 / disputed 1 / undecided 0 | $0.0703 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0334 |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | dependency-config-debt | CONCERN | scripts/cutover_921_minute_sessions.py:93 | Verify still prompts for sudo, and the header's "exactly the commands" claim is false |
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/acquisition/daemon/minute.py:905 | A PARTIAL chunk is re-fetched up to five times in the same walk |
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/acquisition/daemon/minute.py:302 | The truncated-day scan runs universe-wide every cycle, even for a narrowed run |
| haiku | dependency-config-debt | CONCERN | scripts/cutover_common.py\#install | Installer path is hardcoded in sudoers but computed from `__file__` in the script |
| haiku | documentation-drift | CONCERN | deploy/systemd/mt-minute-pass.timer:6-7 | Stagger comment on the minute timer is now false |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | consistency-rot | CONCERN | scripts/cutover_921_minute_sessions.py:45 | Import blocks are not isort-ordered | sol-r: Import ordering is a style issue, not a runtime behavior defect.; opus-high: Import ordering is a lint/style issue, not a behavior defect. |
