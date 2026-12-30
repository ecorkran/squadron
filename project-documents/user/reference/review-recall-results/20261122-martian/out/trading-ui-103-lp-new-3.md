## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.2614 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0112 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 7 → 5 findings | $0.0007 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | dependency-config-debt | CONCERN | eslint.config.js:55-79 | Whole-file suppression of `react-hooks/refs` |
| haiku-xhigh | architectural-decay | CONCERN | src/chart/use-chart-provider.ts:167-324 | Hook file and mount effect exceed the project's size guides |
| haiku-xhigh | architectural-decay | CONCERN | src/chart/use-chart-provider.ts:173 | The hook constructs the concrete provider, bypassing the IChartProvider seam |
| haiku-xhigh | architectural-decay | CONCERN | src/test/use-chart-provider.errors.test.tsx:30-52 | Test setup code is copied across four suites |
| haiku-xhigh | test-debt | CONCERN | src/test/use-chart-provider.errors.test.tsx:255-282 | Teardown-race tests cannot fail, and the funnel's post-teardown behavior is never asserted |
| haiku-xhigh | test-debt | CONCERN | src/test/support/chart-provider-spy.ts:237-253 | `resetChartSpy` does not clear queued once-implementations |
| haiku-xhigh | dependency-config-debt | CONCERN | tsconfig.node.json:26 | E2E specs are not type-checked |
| haiku | documentation-drift | CONCERN | src/chart/use-chart-provider.ts\#setOperationError | The error field is documented as "the first error", but the funnel overwrites it with the latest error |
| haiku | documentation-drift | CONCERN | e2e/smoke.spec.ts:9-10 | The smoke spec points the product chart assertions at the harness spec |
| haiku | test-debt | CONCERN | e2e/chart-live.spec.ts\#hexToRgba | The hex-to-RGBA helper assumes the surface token is `\#rrggbb` |
