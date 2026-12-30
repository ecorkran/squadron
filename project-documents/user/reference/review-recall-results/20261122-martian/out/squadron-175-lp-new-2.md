## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.6668 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0645 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 4 findings | $0.0008 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/review/review_client.py:321 | Synchronous TOML reads on the event loop, from uncached alias lookups, with no load test |
