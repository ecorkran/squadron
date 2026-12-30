## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.4344 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0201 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | FAIL | tests/load | No load test covers the Runner's concurrency and subprocess paths |
| haiku-xhigh | documentation-drift | CONCERN | src/amoeba/runner/faults.py:1-4 | The faults module header and the tick docstring describe code that has moved |
| haiku-xhigh | test-debt | CONCERN | tests/runner/crash_entry.py:149-163 | The crash proof hand-wires the Runner instead of using the production factory |
