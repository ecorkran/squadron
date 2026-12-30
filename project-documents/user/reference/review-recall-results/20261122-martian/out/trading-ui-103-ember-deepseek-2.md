## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 9 findings | $0.0150 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 7 findings | $0.0112 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 2 → 1 findings | $0.0004 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | documentation-drift | CONCERN | src/chart/chart-operations.ts:77 | Documented behavior contradicts implementation in three places |
| muse-ember | architectural-decay | CONCERN | src/test/use-chart-provider.errors.test.tsx:32 | Test container-measurement stub duplicated across four suites |
| deepseek4-flash | test-debt | CONCERN | src/test/use-chart-provider.facade.test.tsx:181 | `disposed: false` index in the facade test asserts against a spy written by a different provider instance than it inspects |
| deepseek4-flash | architectural-decay | CONCERN | src/test/use-chart-provider.translation.test.tsx:40 | Test files duplicate `measuredRect()` / `Host` scaffolding four times |
| deepseek4-flash | documentation-drift | CONCERN | src/chart/use-chart-provider.ts:165 | `useChartProvider` takes a `style` argument that is read only once via `useRef`, silently ignoring later values |
