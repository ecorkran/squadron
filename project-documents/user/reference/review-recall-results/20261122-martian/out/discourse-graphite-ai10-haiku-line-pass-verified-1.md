## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 20 findings | $0.0989 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 13 findings | $0.0099 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 23 → 16 findings | $0.0031 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 3 / disputed 1 / undecided 0 | $0.0651 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0891 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 3 / disputed 1 / undecided 0 | $0.0055 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0306 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | spec/controllers/admin/embeddable_hosts_controller_spec.rb:1-9 | Admin controller specs only check inheritance |
| haiku-xhigh | test-debt | CONCERN | spec/models/topic_spec.rb:1403-1405 | A topic spec passes for the wrong reason |
| haiku-xhigh | test-debt | CONCERN | test/javascripts/helpers/create-pretender.js.es6:226-229 | The fruit mock ignores the requested id |
| haiku | test-debt | CONCERN | test/javascripts/models/store-test.js.es6\#find embedded | JS store test requests fruit 2 but the mock always returns fruit 1's data |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku | consistency-rot | CONCERN | spec/models/embeddable_host_spec.rb | Test describe label names a method that no longer exists | sol-r: The outdated test description is a naming issue, not a behavior defect.; opus-high: Even if the describe label is stale, a mismatched test label is a naming issue, not a behavior defect. |
