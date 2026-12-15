## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $0.2699 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0179 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/chart/use-chart-provider.ts:286-301 | Product path carries lifecycle-test scaffolding and an empty effect |
| haiku-xhigh | architectural-decay | CONCERN | src/chart/use-chart-provider.ts:167-324 | Hook and mount effect far exceed the ~50-line function budget |
| haiku-xhigh | dependency-config-debt | CONCERN | eslint.config.js:75-77 | Lint rule disabled for the whole hook file, not at the one call site |
| haiku-xhigh | test-debt | CONCERN | src/test/use-chart-provider.translation.test.tsx:205-215 | "does not translate after unmount" cannot fail for the reason it names |
| haiku-xhigh | test-debt | CONCERN | src/test/support/chart-provider-spy.ts:248-253 | `resetChartSpy` does not clear queued `mockImplementationOnce` calls |
| haiku | documentation-drift | CONCERN | e2e/smoke.spec.ts:10 | Smoke spec header points the chart assertion at the wrong spec file |
