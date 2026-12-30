## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 9 findings | $0.0376 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 5 findings | $0.0124 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 3 → 2 findings | $0.0005 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | pkg/services/cleanup/cleanup.go:77 | Cleanup ticker reduced tenfold for all jobs without justification |
| muse-ember | performance-resource | CONCERN | pkg/services/annotations/annotationsimpl/xorm_store.go:608 | SQLite large-batch path builds the IN list quadratically and keys off config instead of actual IDs |
| muse-ember | performance-resource | CONCERN | pkg/services/annotations/annotationsimpl/xorm_store.go\#deleteByIDs | New in-memory fetch/delete path has no upper bound on configured batch size |
| muse-ember | test-debt | CONCERN | pkg/services/annotations/annotationsimpl/cleanup_test.go:116 | Subtest cleanup is registered after setup and relies on reused explicit IDs |
| muse-ember | test-debt | CONCERN | pkg/services/annotations/annotationsimpl/cleanup_test.go:98 | New batch helpers and dialect branches lack targeted tests |
| deepseek4-flash | performance-resource | CONCERN | pkg/services/cleanup/cleanup.go:77 | Cleanup job interval reduced 10x with no configuration knob or rationale |
| deepseek4-flash | performance-resource | CONCERN | pkg/services/annotations/annotationsimpl/xorm_store.go:609-615 | Quadratic string building and mismatched guard in the SQLite ID-inlining branch |
