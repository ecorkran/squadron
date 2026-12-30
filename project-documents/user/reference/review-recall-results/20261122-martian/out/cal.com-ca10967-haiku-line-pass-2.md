## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 20 findings | $0.1546 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.0099 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 20 → 14 findings | $0.0028 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | packages/core/EventManager.ts:341-368 | Credential-loading and destination-array logic is copied across the codebase |
| haiku-xhigh | performance-resource | CONCERN | packages/features/bookings/lib/handleCancelBooking.ts:423-468 | Recurring cancellation fan-out runs once per calendar reference |
| haiku-xhigh | test-debt | CONCERN | packages/core/EventManager.ts\#create | Behavior changes have no test coverage |
