## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 15 findings | $0.4802 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0256 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/sdk_session.py:455 | Synchronous config reads run on the event loop inside async functions |
| haiku | documentation-drift | CONCERN | src/squadron/review/models.py\#ReviewResult | Field comment says unreported values render "not reported", but the renderer prints "not computed" |
