## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.5755 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0264 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku | test-debt | CONCERN | test/unit/test_cutover_227.py\#test_tick_commands_extracted_from_the_rendered_file | Tick command check asserts nothing because of a split on the wrong delimiter |
| haiku | test-debt | CONCERN | test/unit/test_cutover_227.py\#ctx | Test fixture gives the tick cluster the production URL key |
