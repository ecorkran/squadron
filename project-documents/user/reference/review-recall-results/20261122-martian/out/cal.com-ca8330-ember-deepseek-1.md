## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 8 findings | $0.0204 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 7 findings | $0.0206 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 7 findings | $0.0020 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | packages/trpc/server/routers/viewer/slots.ts\#checkIfIsAvailable | Timezone conversions are recomputed repeatedly on the hot path |
| muse-ember | test-debt | CONCERN | apps/web/test/lib/getSchedule.test.ts | New logic lacks tests for its critical branches |
| deepseek4-flash | architectural-decay | CONCERN | packages/lib/slots.ts:212-214 | Date-override offset math is duplicated with two different implementations |
| deepseek4-flash | test-debt | CONCERN | apps/web/test/lib/getSchedule.test.ts:788-806 | New test does not cover the new code paths, and the matcher cannot detect missing slots |
