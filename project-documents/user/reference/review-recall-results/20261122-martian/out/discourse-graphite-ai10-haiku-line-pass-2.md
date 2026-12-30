## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 21 findings | $0.1418 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 13 findings | $0.0089 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 23 → 18 findings | $0.0028 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | spec/controllers/admin/embeddable_hosts_controller_spec.rb:5-7 | Controller specs only check the class hierarchy |
| haiku-xhigh | test-debt | CONCERN | spec/models/topic_spec.rb:1403-1405 | The "is false if embeddable_host is blank" test no longer tests what it names |
| haiku-xhigh | test-debt | CONCERN | test/javascripts/models/store-test.js.es6:111 | store-test requests id 2 but the fixture always returns apple |
| haiku | test-debt | CONCERN | spec/models/embeddable_host_spec.rb | Model spec describe block names a method that no longer exists |
| haiku | test-debt | CONCERN | test/javascripts/helpers/create-pretender.js.es6\#fruits/:id | Mock ignores the requested id, so the `find embedded` test does not test id 2 |
