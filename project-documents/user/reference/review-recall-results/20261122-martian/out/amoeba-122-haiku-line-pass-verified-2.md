## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.4077 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0233 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 1 / undecided 0 | $0.0393 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0276 |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/amoeba/runner/tenant.py:149 | Caught exception makes the tick report work, so the loop never idles |
| haiku-xhigh | test-debt | CONCERN | src/amoeba/runner/tenant.py\#RunnerTenant | Runner has no load test |
| haiku-xhigh | documentation-drift | CONCERN | src/amoeba/runner/faults.py:4 | Stale module docstring contradicts the code |
| haiku | documentation-drift | CONCERN | src/amoeba/runner/faults.py:4 | faults.py module docstring says escalation is still to come, but this diff adds it |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | type-contract-debt | CONCERN | tests/runner/crash_entry.py\#_hooked | Test code suppresses type errors instead of typing the fixtures | sol-r: The finding concerns typing practices and test structure without identifying a behavior defect.; opus-high: The `\# type: ignore` comments and missing annotations do exist, but they are typing and style issues in test code, not behavior defects. |
