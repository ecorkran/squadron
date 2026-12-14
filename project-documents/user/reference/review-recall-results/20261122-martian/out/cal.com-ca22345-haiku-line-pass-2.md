## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 9 findings | $0.0279 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0045 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 3 → 3 findings | $0.0004 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | packages/lib/server/service/insightsBooking.ts:72-80 | Dead branches in getBaseConditions |
| haiku-xhigh | test-debt | CONCERN | packages/lib/server/service/__tests__/insightsBooking.integration-test.ts:435-437 | Caching tests removed with no replacement |
