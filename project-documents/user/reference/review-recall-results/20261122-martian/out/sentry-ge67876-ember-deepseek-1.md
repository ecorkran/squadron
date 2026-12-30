## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 9 findings | $0.0405 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 10 findings | $0.0163 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 7 findings | $0.0012 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | tests/sentry/integrations/github/test_integration.py:379 | Tests enshrine the predictable state, and `test_installation_not_found` no longer tests the 404 path |
| deepseek4-flash | test-debt | CONCERN | tests/sentry/integrations/github/test_integration.py\#test_installation_not_found | `test_installation_not_found` no longer exercises the installation-not-found path |
| deepseek4-flash | architectural-decay | CONCERN | src/sentry/integrations/github/integration.py\#get_document_origin | Document-origin logic duplicated from `IntegrationPipeline._dialog_response` |
| deepseek4-flash | other | CONCERN | src/sentry/integrations/github/integration.py\#error | Default error message is not i18n-extractable |
