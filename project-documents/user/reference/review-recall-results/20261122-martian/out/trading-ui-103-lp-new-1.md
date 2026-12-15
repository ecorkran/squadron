## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.2635 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0088 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 4 findings | $0.0005 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/chart/use-chart-provider.ts:97-99 | Operation-error state is documented as "first error" but stores the latest |
| haiku-xhigh | architectural-decay | CONCERN | src/chart/use-chart-provider.ts:167-324 | The mount effect is a ~150-line function in a 366-line file |
| haiku-xhigh | dependency-config-debt | CONCERN | eslint.config.js:75-78 | `react-hooks/refs` is disabled for the whole hook file |
| haiku-xhigh | test-debt | CONCERN | src/chart/use-chart-provider.ts:216-222 | Hook tests use a spy that does not enforce the real provider's lifecycle |
| haiku-xhigh | test-debt | CONCERN | src/routes/chart-route.tsx:95-104 | The `ChartRoute` error region and style reader have no tests |
| haiku | documentation-drift | CONCERN | src/routes/chart-route.tsx\#readChartStyle | readChartStyle doc says it returns undefined for an empty token, but it only does so when all tokens are empty |
