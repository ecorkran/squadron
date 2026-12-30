## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.0457 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0037 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 8 findings | $0.0013 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 3 / disputed 1 / undecided 0 | $0.0640 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.1159 |
| verify haiku > sol-r | verify | sol-r | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | apps/web/test/lib/getSchedule.test.ts:788-804 | Tests do not cover any of the new branches that are wrong |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | type-contract-debt | CONCERN | packages/lib/slots.ts:212-213 | Optional `timeZone` is used without a guard in the slot generator | sol-r: The optional argument alone establishes no defect, and the finding leaves its runtime consequences unverified.; opus-high: No current caller can reach this: the only path with overrides (`slots.ts:410-415`) always sets `timeZone` from `getUserAvailability`, which falls back to the user's own time zone. The finding itself admits the case is unverified and safe today, so it is a type-tightening suggestion, not a real defect. |
