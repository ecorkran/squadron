## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.4318 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 8 findings | $0.0448 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 4 findings | $0.0005 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 1 / undecided 0 | $0.0819 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.1195 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0051 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0337 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | FAIL | tests/load | No load-tier test for the Runner's subprocess and concurrency paths |
| haiku-xhigh | documentation-drift | CONCERN | src/amoeba/runner/faults.py:1-4 | faults.py module docstring says escalation is not here yet |
| haiku | documentation-drift | CONCERN | src/amoeba/runner/faults.py:1-8 | Module docstring says escalation writes come later, but this diff adds `escalate` |
| haiku | test-debt | CONCERN | tests/runner/test_budget_coverage.py:1-8 | Budget-coverage test docstring claims a guarantee the test does not provide |
| haiku | test-debt | CONCERN | src/amoeba/runner/tenant.py\#RunnerTenant.tick | No load test for the Runner's concurrency and subprocess paths |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | error-handling-observability | CONCERN | src/amoeba/runner/observe.py\#_after_launch_poll | Exit code 2 with no run state stops the whole process | sol-r: Exiting the process for any launch exit 2 with no run state explicitly matches the design contract.; opus-high: The code does exactly what the finding describes, but the slice 122 design (D6/D8) and the architecture both require this: a launch that exits 2 with no run state must stop the whole process with `UPSTREAM_SHAPE`, so this is the documented contract, not a defect. |
| haiku | type-contract-debt | CONCERN | src/amoeba/runner/probes.py\#probe_link | External `cf` output is parsed with `json.loads` and `isinstance`, not Pydantic | sol-r: The probe intentionally checks only top-level JSON shape; not using Pydantic identifies no behavioral defect.; opus-high: The code does parse the `cf` output with `json.loads` and `isinstance` checks, but the probe only needs to confirm the top-level shape, and it does that correctly. The finding is about a coding convention and a precedent it might set, not a behavior defect. |
