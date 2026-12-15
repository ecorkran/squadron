## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.4649 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0136 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 5 findings | $0.0007 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/squadron/providers/sdk/provider.py:89 | Settings policy says no path may leave `setting_sources` unset, but `sq serve` SDK agents do |
| haiku-xhigh | dependency-config-debt | CONCERN | src/squadron/pipeline/sdk_turns.py:13 | The SDK floor is not raised for the APIs the new code imports |
