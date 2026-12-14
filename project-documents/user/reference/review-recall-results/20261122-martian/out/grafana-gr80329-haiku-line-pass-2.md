## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 7 findings | $0.0422 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0052 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 3 findings | $0.0011 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | pkg/services/annotations/annotationsimpl/xorm_store.go:609-612 | SQLite inline ID list built by quadratic string concatenation |
| haiku-xhigh | other | CONCERN | pkg/services/cleanup/cleanup.go:77 | Cleanup interval cut from 10 minutes to 1 minute for every job |
| haiku-xhigh | test-debt | CONCERN | pkg/services/annotations/annotationsimpl/cleanup_test.go:116-127 | Test cleanup is registered after the fixtures are inserted |
