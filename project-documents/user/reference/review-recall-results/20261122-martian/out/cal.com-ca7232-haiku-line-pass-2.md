## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 15 findings | $0.0909 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.0081 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 7 findings | $0.0020 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | packages/trpc/server/routers/viewer/workflows.tsx:848-1010 | Dead commented-out `testAction` block is re-indented in this diff |
| haiku-xhigh | architectural-decay | CONCERN | packages/trpc/server/routers/viewer/workflows.tsx:1-10 | Unused `Prisma` import left in workflows.tsx |
| haiku-xhigh | test-debt | CONCERN | packages/features/ee/workflows/lib/reminders/emailReminderManager.ts:197 | No tests cover the reminder lifecycle this diff changes |
| haiku | documentation-drift | CONCERN | packages/features/ee/workflows/api/scheduleEmailReminders.ts | Comment says "within the next hour" but the query has no lower bound |
