## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 10 findings | $0.0445 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 10 findings | $0.0470 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 7 findings | $0.0011 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | src/sentry/integrations/source_code_management/commit_context.py\#PRCommentWorkflow.get_environment_info | PR comment environment lookup adds per-issue Snuba queries and swallows errors at info level |
| muse-ember | architectural-decay | CONCERN | src/sentry/grouping/parameterization.py:335 | Dead duplicated regex-match handler left in grouping parameterization |
| deepseek4-flash | test-debt | CONCERN | tests/sentry/api/endpoints/test_browser_reporting_collector.py:62-71 | Removed test coverage for the custom reports+json parser and request logging |
