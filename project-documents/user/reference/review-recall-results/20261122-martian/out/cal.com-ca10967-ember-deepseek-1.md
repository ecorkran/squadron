## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 12 findings | $0.0250 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 13 findings | $0.0238 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 17 → 12 findings | $0.0038 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | architectural-decay | CONCERN | packages/core/EventManager.ts:344 | Duplicated, unscoped credential-from-DB fallback added in three places |
| muse-ember | test-debt | CONCERN | packages/core/EventManager.ts | No tests cover the new multi-calendar behavior |
| deepseek4-flash | architectural-decay | CONCERN | packages/core/EventManager.ts:341-356 | Credential-from-DB mapping copy-pasted three times |
| deepseek4-flash | performance-resource | CONCERN | packages/features/bookings/lib/handleCancelBooking.ts:443-462 | Recurring cancellation deletes are now repeated once per calendar reference |
| deepseek4-flash | test-debt | CONCERN | packages/core/EventManager.ts | Core calendar plumbing refactor lands without unit-test coverage |
