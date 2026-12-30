## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.0450 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0057 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 3 findings | $0.0005 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0485 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0126 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0155 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | other | CONCERN | pkg/services/cleanup/cleanup.go:77 | One-minute ticker changes frequency for every cleanup job |
| haiku-xhigh | performance-resource | CONCERN | pkg/services/annotations/annotationsimpl/xorm_store.go:609-612 | Quadratic string building in the SQLite inline-ID path |
| haiku-xhigh | test-debt | CONCERN | pkg/services/annotations/annotationsimpl/cleanup_test.go:82-96 | "Running the max count delete again" no longer runs the cleaner twice |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku | correctness | CONCERN | pkg/services/annotations/annotationsimpl/xorm_store.go\#deleteByIDs | `strings` package is used in `deleteByIDs` but no import for it appears in the diff | sol-r: xorm_store.go` already imports `"strings"`, so the cited call has its required import.; opus-high: "strings"` is already imported at `xorm_store.go:9`, so the code compiles. |
