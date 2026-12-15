## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.4790 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0208 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 12 → 10 findings | $0.0023 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/sources.py\#_cf_slices_ready_to_implement | New async code blocks the event loop with synchronous subprocess and file I/O |
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/cli/commands/run_item.py:61-65 | The item-resume CLI module imports private names back from `run.py` |
