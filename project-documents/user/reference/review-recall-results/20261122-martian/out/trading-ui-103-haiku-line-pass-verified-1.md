## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $0.3408 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0164 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 0 / undecided 0 | $0.0276 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/chart/use-chart-provider.ts:97-99 | The documented `error` contract says "first"; the code keeps the latest |
| haiku-xhigh | test-debt | CONCERN | src/test/use-chart-provider.errors.test.tsx:255-271 | Two teardown-race tests cannot fail |
| haiku-xhigh | architectural-decay | CONCERN | src/chart/use-chart-provider.ts:286-301 | Mount-time subscriptions are no-op scaffolding in production code |
| haiku-xhigh | dependency-config-debt | CONCERN | eslint.config.js:75-78 | `react-hooks/refs` is off for the whole hook file |
| haiku-xhigh | architectural-decay | CONCERN | src/test/use-chart-provider.errors.test.tsx\#measuredRect | Test fixtures are duplicated across four suites despite the shared support module |
