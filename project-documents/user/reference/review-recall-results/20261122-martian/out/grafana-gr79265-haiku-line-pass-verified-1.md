## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.0317 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0044 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 4 findings | $0.0004 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 1 / undecided 0 | $0.0133 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0229 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0097 |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | pkg/services/anonymous/anonimpl/client.go:44-50 | Tagging now runs synchronously on the login path, and the timeout and panic guard were removed |
| haiku-xhigh | architectural-decay | CONCERN | pkg/server/wire.go:374-375 | Wire registrations still use the old provider shape, and the store is now built by hand |
| haiku-xhigh | test-debt | CONCERN | pkg/services/anonymous/anonimpl/anonstore/database_test.go:51-70 | Tests miss the paths that matter |
| haiku-xhigh | dependency-config-debt | CONCERN | conf/defaults.ini:581-592 | The new `device_limit` option is undocumented |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | consistency-rot | CONCERN | pkg/services/anonymous/anonimpl/anonstore/database.go:16 | Three separate 30-day constants can drift | sol-r: All three constants equal 30 days; possible future drift and inconsistent naming are not current behavior defects.; opus-high: All three constants are `30 * 24 * time.Hour` (`database.go:16`, `api/api.go:18`, `impl.go:25`), so the limit, the usage metric and the admin listing use the same 30-day window today; possible future drift is a code-structure concern, not a current behavior defect. |
