## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 8 findings | $0.0287 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 7 findings | $0.0232 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 3 → 2 findings | $0.0004 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | documentation-drift | CONCERN | src/chart/use-chart-provider.ts:97 | Documented error contract contradicts implementation and tests |
| deepseek4-flash | documentation-drift | CONCERN | src/chart/chart-operations.ts:77 | Type docs contradict the error-state behavior they describe |
| deepseek4-flash | test-debt | CONCERN | src/test/support/chart-provider-spy.ts:237-253 | `resetChartSpy` does not clear `mockImplementationOnce` queues for the mocks the suites actually arm |
| deepseek4-flash | architectural-decay | CONCERN | src/test/use-chart-provider.errors.test.tsx\#measuredRect | Duplicated container-measurement fixture across four hook test files |
