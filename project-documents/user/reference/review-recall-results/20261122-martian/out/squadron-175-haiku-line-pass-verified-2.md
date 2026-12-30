## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.6708 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.1033 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 9 findings | $0.0017 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 3 / disputed 0 / undecided 0 | $0.0547 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 2 / undecided 0 | $0.0353 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 1 / disputed 1 / undecided 0 | $0.1258 |

### Not gating

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku | correctness | CONCERN | src/squadron/pipeline/sdk_session.py\#_collect_turns | Tokens from an error result may be counted twice | sol-r: The error branch raises before collect runs, so each error result’s usage is folded only once.; opus-high: in `sdk_session.py:361-366` the error branch folds the error result and raises before `turns.collect(sdk_msg)` at line 367, so that message's usage is only counted once. |
