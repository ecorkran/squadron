## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.5821 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0346 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 11 → 9 findings | $0.0010 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/item_resume.py:139-160 | Item resume runs blocking subprocess and file I/O inside async functions |
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/cli/commands/run_item.py:61-65 | `run_item.py` imports private helpers from `run.py`, which imports it back |
| haiku-xhigh | test-debt | CONCERN | src/squadron/pipeline/run_lock.py | No load-tier test covers the new cross-process run lock |
