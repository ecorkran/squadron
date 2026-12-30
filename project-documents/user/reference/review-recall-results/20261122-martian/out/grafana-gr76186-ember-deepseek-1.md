## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 6 findings | $0.0201 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 7 findings | $0.0135 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 3 → 3 findings | $0.0004 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | pkg/services/pluginsintegration/clientmiddleware/contextual_logger_middleware.go:26 | New contextual-logging path has no test coverage |
| deepseek4-flash | test-debt | CONCERN | pkg/services/pluginsintegration/clientmiddleware/contextual_logger_middleware.go:14 | New ContextualLoggerMiddleware and logger-context path ship without tests |
