## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.5901 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0619 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 11 → 11 findings | $0.0018 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 5 / disputed 0 / undecided 0 | $0.1518 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 2 / undecided 0 | $0.0896 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 2 / undecided 0 | $0.0652 |

### Not gating

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku | correctness | CONCERN | src/squadron/pipeline/sdk_session.py\#_collect_turns | `_collect_turns` may fold the same error result twice | sol-r: The error-result branch folds and raises before turns.collect runs, so the result is counted only once.; opus-high: The `is_error` branch at `sdk_session.py:361-366` folds the result and then raises before `turns.collect(sdk_msg)` at line 367, so that message is counted only once. |
| haiku | correctness | CONCERN | src/squadron/cli/commands/review.py | `alias_name` is referenced in the CLI review path without a visible definition | sol-r: alias_name is assigned in the same scope using the flag/config/template model cascade before being passed onward.; opus-high: alias_name` is assigned at `review.py:766` from `_resolve_model(...)` in `_run_review_command`, before it is used at line 789, so there is no `NameError`. |
