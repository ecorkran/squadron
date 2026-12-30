## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.3057 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0085 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0005 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 1 / undecided 0 | $0.0171 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0150 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0078 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0412 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/chart/chart-operations.ts:77 | `error` is documented as the first error, but each failure overwrites it |
| haiku-xhigh | test-debt | CONCERN | src/test/support/chart-provider-spy.ts:248-253 | `resetChartSpy` does not clear queued `mockImplementationOnce` entries |
| haiku | documentation-drift | CONCERN | e2e/smoke.spec.ts:6-9 | Smoke spec points readers to the wrong e2e file for the live chart assertions |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | type-contract-debt | CONCERN | src/routes/chart-route.tsx:57 | Exported `ChartRoute` has no return-type annotation | sol-r: The missing return-type annotation is a style issue, not a behavior defect.; opus-high: A missing return-type annotation is a style issue, not a behavior defect. |
| haiku | correctness | CONCERN | e2e/chart-live.spec.ts:hexToRgba | Pixel comparison assumes the surface token is a `\#rrggbb` hex string | sol-r: The theme defines `--color-surface` as `\#161a1e`, which the helper parses correctly; alternative formats are hypothetical.; opus-high: The theme defines `--color-surface` as `\#161a1e` (`src/styles/theme.css:19`), so `hexToRgba` parses it correctly. The failure the finding describes only happens if the token format changes later, so it is a robustness point about a test, not a current defect. |
