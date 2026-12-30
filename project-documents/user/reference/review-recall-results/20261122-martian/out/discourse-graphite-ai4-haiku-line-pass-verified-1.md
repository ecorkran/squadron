## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 21 findings | $0.2371 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0064 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 9 findings | $0.0010 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 6 / disputed 0 / undecided 0 | $0.0368 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | lib/topic_retriever.rb:40-42 | Anonymous requests can trigger full feed downloads with no timeouts |
| haiku-xhigh | dependency-config-debt | CONCERN | Gemfile:210 | Gemfile.lock does not include the two new gems |
| haiku-xhigh | dependency-config-debt | CONCERN | app/views/layouts/embed.html.erb:4 | Embed stylesheet and script may not be precompiled |
| haiku-xhigh | test-debt | CONCERN | spec/models/topic_embed_spec.rb:1-48 | Tests miss the security-sensitive and failure-prone paths |
| haiku | test-debt | CONCERN | spec/controllers/embed_controller_spec.rb:8 | Spec name says 404, but the assertion only checks for a non-success response |
