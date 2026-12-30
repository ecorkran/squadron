## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 4 findings | $0.0363 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0024 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 0 / undecided 0 | $0.0651 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | public/app/plugins/datasource/loki/shardQuerySplitting.test.ts:110-112 | The test locks in the redundant call count and mocks away the second pass |
| haiku-xhigh | test-debt | CONCERN | public/app/plugins/datasource/loki/shardQuerySplitting.test.ts:84-101 | The new tests expect `$__auto` to be resolved on the frontend, which production intentionally avoids |
