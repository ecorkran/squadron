## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 10 findings | $0.0223 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 9 findings | $0.0218 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 6 findings | $0.0011 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | architectural-decay | CONCERN | packages/app-store/googlecalendar/lib/CalendarService.ts\#fetchAvailabilityAndSetCache | Dead SelectedCalendar updatedAt/googleChannelId plumbing plus opaque empty-data write |
| muse-ember | test-debt | CONCERN | packages/trpc/server/routers/viewer/calendars/deleteCache.handler.ts\#deleteCacheHandler | No tests for new repository method, delete authorization, or dropdown gating |
| muse-ember | dependency-config-debt | CONCERN | scripts/test-gcal-webhooks.sh | Local tunnel script committed with host-specific, unsafe assumptions |
| deepseek4-flash | architectural-decay | CONCERN | packages/app-store/googlecalendar/lib/CalendarService.ts:1022-1023 | Updating `SelectedCalendar.updatedAt` via `updateManyByCredentialId(..., {})` relies on implicit Prisma behaviour and has no consumer |
| deepseek4-flash | test-debt | CONCERN | packages/features/calendar-cache/calendar-cache.repository.test.ts | No tests for the new repository query, the tRPC mutation, or the new webhook-side write |
