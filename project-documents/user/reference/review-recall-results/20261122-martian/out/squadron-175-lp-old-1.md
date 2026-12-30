## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.9555 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.1734 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 8 findings | $0.0021 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | tests/stats/test_reviews_report.py:106-115 | The frontmatter-only test does not check what it claims |
