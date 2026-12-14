## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 16 findings | $0.7146 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.1916 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 8 findings | $0.0009 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | tests/sentry/api/endpoints/test_browser_reporting_collector.py:66-67 | The Reporting API content type is no longer tested |
| haiku-xhigh | other | CONCERN | src/sentry/projectoptions/defaults.py:205 | Autofix default changed to "off" for every project that never set it |
| haiku-xhigh | architectural-decay | CONCERN | src/sentry/grouping/parameterization.py:335-343 | Dead code left behind by the refactors |
| haiku | test-debt | CONCERN | static/app/views/explore/contexts/pageParamsContext/visualizes.spec.tsx | Test name says "bar charts" but the assertions expect LINE charts |
