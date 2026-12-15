## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.7138 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0676 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 7 findings | $0.0018 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/models/aliases.py:335 | Synchronous alias-file reads run on the event loop in async action paths |
| haiku | other | CONCERN | src/squadron/pipeline/sdk_turns.py | Changed lines exceed the 88-column limit that `ruff` (rule E) enforces |
