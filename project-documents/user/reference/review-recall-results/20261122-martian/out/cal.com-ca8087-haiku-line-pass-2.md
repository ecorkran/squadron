## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.0357 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0048 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 7 → 5 findings | $0.0015 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | packages/app-store/index.ts:3-30 | The app-store index change does not make loading lazy, and its promises are unhandled |
| haiku-xhigh | test-debt | CONCERN | packages/features/bookings/lib/handleCancelBooking.ts | No tests cover the changed cancel, reschedule, refund, or video paths |
