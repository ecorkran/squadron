## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 7 findings | $0.0228 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 5 findings | $0.0134 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 4 findings | $0.0015 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | spec/serializers/user_serializer_spec.rb:76-92 | Tests cover only three well-formed paths and miss the new branches and trust boundary |
| deepseek4-flash | test-debt | CONCERN | spec/serializers/user_serializer_spec.rb:67-92 | New logic ships without tests for its uncovered branches or its guard |
