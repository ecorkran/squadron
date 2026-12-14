## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.6120 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0159 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 5 findings | $0.0007 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 1 / undecided 0 | $0.0723 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0482 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0045 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0258 |

### Not gating

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | consistency-rot | CONCERN | src/squadron/pipeline/actions/compact.py:111-114 | Compact prompt-only query bypasses the settings policy | sol-r: The cited compact.py path was not touched by this change.; opus-high: The code does call `query()` with bare `ClaudeAgentOptions(max_turns=1)`, but `compact.py` is not among the changed files, so this is existing behavior in code the change did not touch. |
| haiku | correctness | CONCERN | tests/config/test_keys.py\#TestPipelineConfigKeys | New test calls `get_typed_config` with no import visible in the diff | sol-r: get_typed_config` is imported at module level from `squadron.config.manager`.; opus-high: get_typed_config` is imported at module level in `tests/config/test_keys.py:10`, so the test won't raise a `NameError`. |
