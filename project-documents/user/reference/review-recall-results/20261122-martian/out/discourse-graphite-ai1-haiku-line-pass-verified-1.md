## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.0298 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0023 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 4 findings | $0.0007 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 0 / undecided 0 | $0.0211 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | FAIL | test/javascripts/lib/utilities-test.js.es6:52-61 | Existing JS test for oversized uploads now fails and was not updated |
| haiku-xhigh | test-debt | CONCERN | app/controllers/uploads_controller.rb:63-70 | New reduction path and `OptimizedImage` refactor have no test coverage |
