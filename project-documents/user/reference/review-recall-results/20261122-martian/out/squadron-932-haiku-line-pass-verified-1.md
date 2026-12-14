## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.5538 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0262 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 1 / undecided 0 | $0.0572 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.1173 |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/actions/dispatch.py:143 | Blocking config-file reads run inside `async def` code paths |
| haiku-xhigh | test-debt | CONCERN | src/squadron/pipeline/sdk_session.py\#SDKExecutionSession._collect_turns | No load test covers the new concurrent wait and idle-timeout path |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | correctness | CONCERN | src/squadron/server/routes/agents.py:49 | `sq serve` SDK agents leave `setting_sources` unset, which contradicts the stated policy | sol-r: Serve agents are explicitly outside the automated settings policy, and the new default intentionally disables memory for paths that do not opt in.; opus-high: server/routes/agents.py` was not changed, and the slice puts `sq serve` out of scope. Leaving `setting_sources` unset there is existing behavior, and the provider keeps it on purpose. Turning auto-memory off for serve agents is the intended D11 behavior, so what remains is a docstring wording gap, not a behavior defect. |
