## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 8 findings | $0.0291 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 16 findings | $0.0315 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 15 → 11 findings | $0.0026 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | spec/controllers/admin/embeddable_hosts_controller_spec.rb:4-7 | New controller specs assert only inheritance |
| muse-ember | architectural-decay | CONCERN | app/controllers/admin/embedding_controller.rb:9-11 | Dead saveChanges and no-op embedding update misrepresent the API contract |
| deepseek4-flash | test-debt | CONCERN | spec/controllers/admin/embeddable_hosts_controller_spec.rb:5-9 | Admin controller specs only assert the inheritance chain |
| deepseek4-flash | test-debt | CONCERN | spec/models/topic_spec.rb:1403-1408 | `expandable_first_post?` spec is now vacuous and mislabelled |
| deepseek4-flash | architectural-decay | CONCERN | app/controllers/admin/embedding_controller.rb:10-12 | Dead no-op save path for the embedding page |
