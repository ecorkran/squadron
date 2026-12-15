## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.2680 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0093 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 6 findings | $0.0007 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | src/test/use-chart-provider.errors.test.tsx\#makes a subscription callback fired after teardown inert | Teardown-race test cannot fail |
| haiku-xhigh | test-debt | CONCERN | src/routes/chart-route.tsx:95-104 | The route's error alert is never rendered in a test |
| haiku-xhigh | dependency-config-debt | CONCERN | eslint.config.js:75-78 | File-wide `react-hooks/refs` disable covers the hook's own ref reads |
| haiku | test-debt | CONCERN | src/test/support/chart-provider-spy.ts\#resetChartSpy | `resetChartSpy` does not clear queued `mockImplementationOnce` overrides for create, resize, or destroy |
