## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 18 findings | $0.7871 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0434 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 8 → 6 findings | $0.0008 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/item_resume.py:139-160 | Blocking git, cf and file I/O run inside an async function |
| haiku-xhigh | test-debt | CONCERN | tests/pipeline/test_item_resume_plan_batches.py:34-38 | The planning-batch resume test cannot reach the case it is meant to cover |
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/cli/commands/run_item.py:61-65 | `run_item.py` imports private helpers from `run.py`, which imports it back |
