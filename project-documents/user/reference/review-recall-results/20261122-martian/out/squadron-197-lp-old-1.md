## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.5466 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0183 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 8 findings | $0.0016 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | src/squadron/cli/commands/run_item.py:78-87 | The real CLI item-resume path has no test |
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/cli/commands/run_item.py:61-65 | run_item.py imports private names back from run.py, forming a cycle |
| haiku | performance-resource | CONCERN | src/squadron/pipeline/batch_report.py\#_write_atomic | `_write_atomic` leaks its temp file when the write or rename fails |
