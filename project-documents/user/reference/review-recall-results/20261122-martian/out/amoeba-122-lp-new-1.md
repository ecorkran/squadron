## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.4208 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0179 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 4 findings | $0.0005 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/amoeba/runner/tenant.py:149 | A tenant tick that hits an unexpected error reports work, so the host loop never idles |
| haiku | test-debt | CONCERN | tests/runner/test_end_to_end.py\#test_the_shape_error_exits_fifteen_through_the_cli_boundary | The CLI boundary test may use the wrong module object |
