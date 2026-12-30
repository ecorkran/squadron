## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 4 findings | $0.0158 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0012 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | pkg/api/webassets/webassets.go:45-48 | Cache is not re-checked after taking the write lock |
| haiku-xhigh | performance-resource | CONCERN | pkg/api/webassets/webassets.go:48-70 | Exclusive lock is held across file I/O and the CDN fetch, serializing dev-mode requests |
| haiku-xhigh | test-debt | CONCERN | pkg/api/webassets/webassets_test.go | The new locking has no test coverage |
