## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 7 findings | $0.0187 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 7 findings | $0.0172 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 2 → 1 findings | $0.0006 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | architectural-decay | CONCERN | packages/lib/server/service/insightsBooking.ts:68 | Enforced findMany wrapper removed, but no production caller migrated to getBaseConditions |
| muse-ember | documentation-drift | CONCERN | packages/lib/server/service/insightsBooking.ts:106 | Raw fragments lose model binding and their required table context is undocumented |
| muse-ember | test-debt | CONCERN | packages/lib/server/service/__tests__/insightsBooking.integration-test.ts:273 | Tests mirror implementation strings, caching coverage was deleted, and ANY paths are never executed |
| deepseek4-flash | test-debt | CONCERN | packages/lib/server/service/__tests__/insightsBooking.integration-test.ts:432-440 | Caching behavior is no longer covered by tests |
| deepseek4-flash | test-debt | CONCERN | packages/lib/server/service/__tests__/insightsBooking.integration-test.ts:296-305 | Tests assert exact SQL text and rely on unordered query results |
