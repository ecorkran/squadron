## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.0316 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0052 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 3 findings | $0.0006 |
| verify haiku-xhigh > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | pkg/expr/sql/parser_test.go:9-216 | All SQL expression tests are skipped, so the regression passes CI |
| haiku-xhigh | dependency-config-debt | CONCERN | go.sum | go.mod / go.sum / go.work.sum edits cannot be verified and look hand-made |
| haiku-xhigh | documentation-drift | CONCERN | pkg/services/featuremgmt/registry.go:1084 | Feature flag and docs still describe DuckDB functionality that no longer exists |
