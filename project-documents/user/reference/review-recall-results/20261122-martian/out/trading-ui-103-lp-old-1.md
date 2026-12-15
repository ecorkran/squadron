## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 16 findings | $0.2122 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0074 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/chart/use-chart-provider.ts:286-301 | Production hook subscribes no-op handlers only to exercise teardown in tests |
| haiku-xhigh | dependency-config-debt | CONCERN | eslint.config.js:75-78 | `react-hooks/refs` is suppressed for the whole hook file |
| haiku-xhigh | test-debt | CONCERN | src/test/support/chart-provider-spy.ts\#resetChartSpy | `resetChartSpy` says it clears queued once-implementations, but `mockClear` does not |
| haiku | test-debt | CONCERN | e2e/chart-live.spec.ts\#hexToRgba | `hexToRgba` assumes the theme token is hex, so a non-hex `--color-surface` produces a bogus expected pixel |
