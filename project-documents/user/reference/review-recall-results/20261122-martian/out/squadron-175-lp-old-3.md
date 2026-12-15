## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.5600 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 10 findings | $0.0871 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 13 → 12 findings | $0.0011 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/squadron/core/usage.py:33 | `format_usd` does not stop small costs from reading as $0.00 |
| haiku | other | CONCERN | src/squadron/cli/stats_views.py\#render_run_report | Changed lines exceed 88 characters, which ruff E501 would flag |
