## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 18 findings | $0.6813 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0255 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 9 findings | $0.0011 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/item_resume.py:139-160 | Blocking subprocess and file I/O run on the event loop inside `async def` |
| haiku-xhigh | test-debt | CONCERN | src/squadron/pipeline/run_lock.py\#project_run_lock | The run lock has no load-tier test |
