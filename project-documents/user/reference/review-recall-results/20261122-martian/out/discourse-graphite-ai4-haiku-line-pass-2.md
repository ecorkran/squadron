## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 21 findings | $0.1427 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0067 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 12 → 11 findings | $0.0009 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | app/controllers/embed_controller.rb:15 | Each distinct embed URL triggers a job and a full feed poll |
| haiku-xhigh | documentation-drift | CONCERN | app/models/topic_embed.rb:55 | Relative URLs are only converted when root-relative |
| haiku-xhigh | performance-resource | CONCERN | db/migrate/20131219203905_add_cook_method_to_posts.rb:2 | Adding `cook_method` rewrites the posts table |
| haiku-xhigh | dependency-config-debt | CONCERN | Gemfile:210 | Gemfile.lock does not include the two new gems |
| haiku-xhigh | test-debt | CONCERN | spec/jobs/poll_feed_spec.rb | Tests miss the critical and security paths |
| haiku | test-debt | CONCERN | spec/controllers/embed_controller_spec.rb:8 | Test name says "404" but the assertion only checks for a non-success response |
