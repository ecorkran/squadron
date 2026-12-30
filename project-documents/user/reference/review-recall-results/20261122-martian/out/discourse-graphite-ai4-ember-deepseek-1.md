## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 9 findings | $0.0443 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 12 findings | $0.0236 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 14 → 10 findings | $0.0033 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | lib/topic_retriever.rb:41 | Every embed miss can trigger a full feed download and full item scan |
| muse-ember | test-debt | CONCERN | spec/models/topic_embed_spec.rb:29-31 | Tests mock implementation details and lock in the unsafe raw-HTML contract |
| deepseek4-flash | dependency-config-debt | CONCERN | config/application.rb:61 | `embed.js` and `embed.css` are not added to the asset precompile list |
| deepseek4-flash | performance-resource | CONCERN | app/controllers/embed_controller.rb:15 | Every page view of an un-imported embed enqueues a job with no request-level throttling |
| deepseek4-flash | architectural-decay | CONCERN | app/controllers/embed_controller.rb:25-29 | Host-validation and embedder-user lookup logic is duplicated across controller, retriever and job |
| deepseek4-flash | test-debt | CONCERN | spec/controllers/embed_controller_spec.rb:8-57 | New specs mock away the very paths they claim to cover and miss the broken template |
