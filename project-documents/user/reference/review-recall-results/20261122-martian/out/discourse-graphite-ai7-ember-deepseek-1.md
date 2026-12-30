## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 5 findings | $0.0141 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 5 findings | $0.0221 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 3 findings | $0.0031 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| deepseek4-flash | architectural-decay | CONCERN | app/assets/stylesheets/common/base/_topic-list.scss:48 | The `dark-light-choose(scale-color($primary, L), scale-color($secondary, 100-L))` idiom is duplicated ~125 times with hand-computed complements |
