## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.1860 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0080 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 3 → 2 findings | $0.0007 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0051 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0528 |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/chart/chart-operations.ts:77 | Error contract says "first error" but the code keeps the latest |
| haiku-xhigh | documentation-drift | CONCERN | src/chart/use-chart-provider.ts:10 | Hook comments reference planning tasks and describe a stale state |
| haiku-xhigh | architectural-decay | CONCERN | src/test/use-chart-provider.errors.test.tsx:30 | Hook test host and measurement helpers are duplicated across suites |
| haiku-xhigh | dependency-config-debt | CONCERN | eslint.config.js:55-79 | react-hooks/refs is disabled for the whole hook file |
| haiku | test-debt | CONCERN | src/test/use-chart-provider.translation.test.tsx | The "applies the range once a series exists" test only passes because of its operation order |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | type-contract-debt | CONCERN | src/test/support/chart-provider-spy.ts:90 | Provider mock is untyped and does not implement IChartProvider | sol-r: This identifies weaker test typing against hypothetical future contract changes, not an existing behavior defect.; opus-high: The claim is accurate: the mock does not implement `IChartProvider` and its spies take `unknown` parameters. But this is about test typing and how well the tests guard the interface, not a behavior defect in the shipped code. |
