## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.6186 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0198 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 5 findings | $0.0018 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 3 / disputed 0 / undecided 0 | $0.0743 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0105 |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | test/unit/test_cutover_227.py:101 | Two test assertions that cannot fail or assert nothing |
| haiku | documentation-drift | CONCERN | scripts/cutover_227_tick_backup.py | Module docstring says thirteen steps, but the step table has twelve |
| haiku | test-debt | CONCERN | test/unit/test_cutover_227.py\#test_tick_commands_extracted_from_the_rendered_file | Assertion in `test_tick_commands_extracted_from_the_rendered_file` is always true |
