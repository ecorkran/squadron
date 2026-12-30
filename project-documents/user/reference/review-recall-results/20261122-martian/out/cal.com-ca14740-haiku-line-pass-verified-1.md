## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.0484 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0063 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 16 → 12 findings | $0.0017 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 5 / disputed 1 / undecided 0 | $0.0853 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0258 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 0 / undecided 0 | $0.0269 |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | packages/ui/form/MultiEmail.tsx | Second MultiEmail implementation duplicates the form-builder version |
| haiku-xhigh | test-debt | CONCERN | packages/trpc/server/routers/viewer/bookings/addGuests.handler.ts | No tests for the new handler, dialog, or email routing |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | error-handling-observability | CONCERN | packages/trpc/server/routers/viewer/bookings/addGuests.handler.ts:167-171 | Email send failure is swallowed without the error | sol-r: This is a diagnostic-logging improvement rather than a behavior defect, and transport failures already log their errors.; opus-high: The code at lines 167-171 does discard `err`, but it still logs that the send failed and the handler behaves as intended, so missing error details is a logging-quality issue, not a behavior defect. |
