## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.0258 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0051 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 3 findings | $0.0009 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | pkg/services/featuremgmt/registry.go:1084 | Feature flag description, docs, and UI advertise a feature that cannot run |
| haiku-xhigh | test-debt | CONCERN | pkg/expr/reader_test.go | No active test covers the changed SQL path |
| haiku-xhigh | architectural-decay | CONCERN | pkg/expr/sql/db.go:12-14 | Dead stub method duplicates the package-level `TablesList` |
