## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $0.1029 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 8 findings | $0.0075 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 12 → 11 findings | $0.0011 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | pkg/apiserver/rest/dualwriter_mode3_test.go:37-44 | Tests cannot distinguish legacy calls from storage calls, so the legacy path is unverified |
| haiku-xhigh | test-debt | CONCERN | pkg/tests/apis/playlist/playlist_test.go:132-144 | Integration cases never check the legacy side |
| haiku-xhigh | dependency-config-debt | CONCERN | go.work.sum:404 | `go.work.sum` contains a duplicate entry and unrelated checksums |
| haiku | test-debt | CONCERN | pkg/apiserver/rest/dualwriter_mode3_test.go\#TestMode3_Create | Create error-case fixture mocks the wrong store |
| haiku | test-debt | CONCERN | pkg/apiserver/rest/dualwriter_mode3_test.go\#TestMode3_List | List test case name describes behavior that no longer exists |
