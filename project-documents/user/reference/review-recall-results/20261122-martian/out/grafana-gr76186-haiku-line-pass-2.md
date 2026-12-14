## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.0395 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0055 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | pkg/services/pluginsintegration/clientmiddleware/contextual_logger_middleware.go:14 | New ContextualLoggerMiddleware has no tests |
| haiku-xhigh | test-debt | CONCERN | pkg/plugins/log/fake.go:46 | The test logger can't observe LoggerMiddleware's output |
| haiku-xhigh | architectural-decay | CONCERN | pkg/services/pluginsintegration/clientmiddleware/logger_middleware.go:58 | Log fields now depend on middleware order, and the ordering note was removed |
| haiku | test-debt | CONCERN | pkg/services/pluginsintegration/clientmiddleware/metrics_middleware_test.go\#TestInstrumentationMiddleware | Test function name still refers to the removed InstrumentationMiddleware |
