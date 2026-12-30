## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.0534 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0058 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 17 → 13 findings | $0.0010 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | packages/ui/form/MultiEmail.tsx:12 | New `MultiEmail` duplicates the form-builder factory that is marked for replacement |
| haiku-xhigh | test-debt | CONCERN | packages/trpc/server/routers/viewer/bookings/addGuests.handler.ts | No tests cover the new handler, dialog, or email routing |
