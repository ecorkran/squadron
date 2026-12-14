## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 7 findings | $0.0372 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.0057 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 7 → 3 findings | $0.0015 |
| verify haiku-xhigh > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0358 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0710 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | packages/features/bookings/lib/handleCancelBooking.ts\#handler | No tests cover the changed async paths |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku | type-contract-debt | CONCERN | packages/core/CalendarManager.ts:28 | getCalendarCredentials stores an unawaited Promise in its result | sol-r: All callers pass the result to getConnectedCalendars, which awaits each calendar; no synchronous misuse exists.; opus-high: Every caller of `getCalendarCredentials` (in viewer.tsx and the availability/calendar API) only passes its result to `getConnectedCalendars`, which awaits `item.calendar`, so nothing reads the Promise synchronously and the defect never happens. |
