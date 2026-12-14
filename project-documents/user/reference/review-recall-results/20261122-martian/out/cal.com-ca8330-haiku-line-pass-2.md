## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.0544 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0040 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 8 → 6 findings | $0.0023 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | packages/trpc/server/routers/viewer/slots.ts:579-586 | Availability windows are now gated in three places with different rules |
| haiku-xhigh | test-debt | CONCERN | apps/web/test/lib/getSchedule.test.ts:788-804 | New test repeats an existing scenario, and the new gates have no coverage |
