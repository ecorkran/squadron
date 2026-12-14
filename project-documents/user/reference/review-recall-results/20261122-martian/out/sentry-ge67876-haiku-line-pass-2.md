## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.0473 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0055 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 7 → 7 findings | $0.0007 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | tests/sentry/integrations/github/test_integration.py:379-396 | 404 installation test no longer exercises the 404 path |
| haiku-xhigh | other | CONCERN | src/sentry/integrations/github/integration.py:129-146 and 468-490 | Installation error strings are no longer marked for translation |
