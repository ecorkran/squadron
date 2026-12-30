## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.6752 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.1516 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 8 → 7 findings | $0.0013 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/resolver.py\#_resolved | Blocking TOML reads on async paths, and the diff adds more of them |
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/pipeline/sdk_turns.py:141 | Usage plumbing is duplicated at each call site |
