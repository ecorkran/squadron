## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 7 findings | $0.0120 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 8 findings | $0.0119 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 6 findings | $0.0020 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | test/javascripts/lib/utilities-test.js.es6:55 | No test coverage for the new downsizing behavior or changed `downsize` API |
| deepseek4-flash | test-debt | FAIL | app/assets/javascripts/discourse/lib/utilities.js:182 | Client-side upload size check ignores `max_image_size_kb`/`max_attachment_size_kb` and breaks existing tests |
| deepseek4-flash | test-debt | CONCERN | spec/controllers/uploads_controller_spec.rb | New server-side downscaling path has no test coverage |
