## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $0.0523 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0090 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 13 → 9 findings | $0.0020 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 4 / disputed 0 / undecided 0 | $0.0843 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | packages/features/bookings/lib/handleCancelBooking.ts:422-468 | Recurring-cancel deletes run once per calendar reference |
| haiku-xhigh | architectural-decay | CONCERN | packages/core/EventManager.ts:341-368 | Legacy credential lookup is duplicated in EventManager |
| haiku-xhigh | architectural-decay | CONCERN | packages/features/bookings/lib/handleNewBooking.ts\#handler | Destination-calendar wrapping is copied across about ten call sites |
| haiku-xhigh | test-debt | CONCERN | packages/core/CalendarManager.test.ts:1-35 | No unit tests cover the new calendar resolution logic |
| haiku-xhigh | other | CONCERN | packages/features/bookings/lib/handleNewBooking.ts:731-740 | Unrelated and unexplained changes are bundled into the refactor |
