## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $0.5793 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0256 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 6 / disputed 0 / undecided 0 | $0.1392 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/cli/commands/run_item.py:61-65 | The CLI imports its own command module in a cycle, through private helpers |
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/pipeline/batch_report.py\#BatchReport | `BatchReport` mixes the domain model, rendering and file I/O |
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/item_resume.py:139-160 | Async functions call blocking git and cf code directly |
| haiku-xhigh | test-debt | CONCERN | src/squadron/pipeline/run_lock.py\#project_run_lock | No load-tier test for the new concurrency control |
