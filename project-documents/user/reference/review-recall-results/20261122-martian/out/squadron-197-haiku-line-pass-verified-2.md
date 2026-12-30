## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 15 findings | $0.5413 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0238 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 5 / disputed 1 / undecided 0 | $0.0783 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0447 |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/item_resume.py:139-160 | Blocking subprocess and file I/O run inside async functions |
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/batch_report.py:343-355 | A failed report write leaves its temp file behind |
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/cli/commands/run_item.py:61-65 | `run_item.py` and `run.py` import each other |
| haiku-xhigh | test-debt | CONCERN | src/squadron/pipeline/run_lock.py\#project_run_lock | No load-tier test covers the run lock or item resume |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | type-contract-debt | CONCERN | src/squadron/cli/commands/run.py:944-954 | `_locked` may fail pyright's return check (unverified) | sol-r: The speculative pyright diagnostic is unverified and identifies no runtime behavior defect.; opus-high: This is a possible pyright complaint, not a behaviour defect. At runtime `ExitStack` only suppresses an exception if a context manager inside it does, and the run lock doesn't, so `_locked` always returns or raises. |
