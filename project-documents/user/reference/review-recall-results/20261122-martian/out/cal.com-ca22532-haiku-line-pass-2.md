## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.0547 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0057 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | packages/app-store/googlecalendar/lib/CalendarService.ts:1023-1024 | Unused `SelectedCalendar.updatedAt` write and unused selected fields |
| haiku-xhigh | architectural-decay | CONCERN | packages/features/apps/components/CredentialActionsDropdown.tsx:53-65 | Disconnect logic is duplicated instead of shared |
| haiku-xhigh | test-debt | CONCERN | packages/trpc/server/routers/viewer/calendars/deleteCache.handler.ts | New logic ships without tests |
| haiku | documentation-drift | CONCERN | packages/prisma/migrations/20250715160635_add_calendar_cache_updated_at/migration.sql:3 | Migration header says the column has no default, but the SQL adds one |
