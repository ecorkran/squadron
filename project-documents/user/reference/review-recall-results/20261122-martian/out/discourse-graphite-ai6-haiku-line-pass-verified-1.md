## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 7 findings | $0.0234 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0024 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 3 → 3 findings | $0.0005 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0127 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | spec/serializers/user_serializer_spec.rb:76-91 | Two branches of `website_name` are untested and an existing fixture was changed |
| haiku-xhigh | architectural-decay | CONCERN | app/serializers/user_serializer.rb:137-151 | `website_name` re-parses the URL up to four times and relies on a mutating string literal |
