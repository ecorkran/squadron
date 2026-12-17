## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 12 findings | $0.0238 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 11 findings | $0.0177 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 15 → 13 findings | $0.0027 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | packages/trpc/server/routers/viewer/bookings/addGuests.schema.ts:5 | Unbounded guests array enables attendee/email spam amplification |
| muse-ember | architectural-decay | CONCERN | packages/ui/form/MultiEmail.tsx:2 | MultiEmail duplicates the form-builder implementation and imports through the UI barrel cycle |
| muse-ember | test-debt | CONCERN | packages/trpc/server/routers/viewer/bookings/addGuests.handler.ts:22 | No tests cover the new authorization, blacklist, or email-classification logic |
| deepseek4-flash | architectural-decay | CONCERN | packages/trpc/server/routers/viewer/bookings/addGuests.handler.ts:26-146 | New handler duplicates the booking lookup and CalendarEvent assembly instead of reusing `bookingsProcedure` / existing helpers |
| deepseek4-flash | test-debt | CONCERN | packages/trpc/server/routers/viewer/bookings/addGuests.handler.ts | No tests added for the new mutation, email flow, or `MultiEmail` component |
