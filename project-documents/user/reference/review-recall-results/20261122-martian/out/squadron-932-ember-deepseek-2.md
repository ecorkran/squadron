## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 5 findings | $0.0503 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 5 findings | $0.0433 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0007 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | tests/load | No load test for the new background-wait and idle-timeout dispatch path |
| deepseek4-flash | documentation-drift | CONCERN | docs/TEMPLATES.md:31 | `docs/TEMPLATES.md` still documents the old `setting_sources: null` semantics |
| deepseek4-flash | performance-resource | CONCERN | src/squadron/pipeline/sdk_session.py\#_read_turn | The new idle-timeout path abandons `receive_response()` without closing it |
