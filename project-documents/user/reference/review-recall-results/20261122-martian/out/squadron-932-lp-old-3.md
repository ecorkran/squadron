## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.4059 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0107 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku | documentation-drift | CONCERN | src/squadron/review/models.py\#ReviewResult | ReviewResult comment says unreported mode renders "not reported", but the renderer prints "not computed" |
