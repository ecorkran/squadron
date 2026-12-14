## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.0274 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0043 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 2 → 2 findings | $0.0004 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0151 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0663 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0048 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0374 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | packages/lib/server/service/insightsBooking.ts:83-95 | Caching tests were deleted while the caching behavior remains |
| haiku-xhigh | test-debt | CONCERN | packages/lib/server/service/__tests__/insightsBooking.integration-test.ts:437-502 | Authorization clauses are not verified by row-level tests |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | security-hygiene | CONCERN | packages/lib/server/service/insightsBooking.ts:171-174 | Authorization and filter fragments are returned without outer parentheses | sol-r: Existing consumers use the fragments safely; the claimed failure requires a hypothetical caller appending an ungrouped predicate.; opus-high: The fragments are unwrapped, but every place they are combined (`getBaseConditions` line 73, `buildFilterConditions` line 121) wraps each side in parentheses, and the only consumer (test line 483) uses the result alone in `WHERE`. So there is no wrong behavior today, only a risk for a caller that doesn't exist yet. |
| haiku | type-contract-debt | CONCERN | packages/lib/server/service/insightsBooking.ts\#constructor | Constructor options type is widened to a non-discriminated public type that may not match the stored `InsightsBookingServiceOptions` field | sol-r: The constructor uses safeParse and stores only validated data or null; extra teamId fields on user options are stripped by the schema.; opus-high: The constructor doesn't assign the options directly. It runs them through `insightsBookingServiceOptionsSchema.safeParse` (insightsBooking.ts:62-63), and those zod objects aren't strict, so a `teamId` passed with `scope: "user"` gets stripped instead of rejected. |
