## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.5323 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0144 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 9 findings | $0.0010 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 5 / disputed 1 / undecided 0 | $0.1501 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 1 / disputed 0 / undecided 0 | $0.1039 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0584 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 1 / disputed 0 / undecided 0 | $0.1035 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | dependency-config-debt | CONCERN | scripts/cutover_921_minute_sessions.py:93-105 | Repair calls are not covered by the sudoers rule, and verify polling outlives sudo's credential window |
