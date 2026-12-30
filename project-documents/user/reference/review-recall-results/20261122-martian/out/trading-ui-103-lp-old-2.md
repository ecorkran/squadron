## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 16 findings | $0.3281 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0174 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/chart/use-chart-provider.ts\#useChartProvider | The mount effect and the hook file are well past the project's size guide |
| haiku-xhigh | dependency-config-debt | CONCERN | eslint.config.js:55-79 | A file-wide `react-hooks/refs` suppression covers all ref access in the hook |
| haiku-xhigh | test-debt | CONCERN | src/test/use-chart-provider.errors.test.tsx:266-270 | The teardown-race test can't fail, because the guarded subscription handler does nothing |
| haiku-xhigh | test-debt | CONCERN | src/test/support/chart-provider-spy.ts:248-253 | `resetChartSpy` doesn't clear once-implementations, and console spies skip restore on failure |
| haiku-xhigh | test-debt | CONCERN | e2e/chart-live.spec.ts:167-168 | The resize e2e test reads one pixel right after the resize, without waiting for a repaint (unverified) |
| haiku | documentation-drift | CONCERN | e2e/smoke.spec.ts | Smoke spec comment points live-chart assertions at the wrong spec |
| haiku | test-debt | CONCERN | e2e/chart-live.spec.ts\#hexToRgba | Pixel assertion assumes the theme token is a hex color |
| haiku | test-debt | CONCERN | src/test/use-chart-provider.translation.test.tsx | "Does not translate after unmount" passes without exercising the unmount guard |
