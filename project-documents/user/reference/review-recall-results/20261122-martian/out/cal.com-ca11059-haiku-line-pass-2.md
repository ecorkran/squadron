## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.0795 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 9 findings | $0.0100 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 22 → 15 findings | $0.0016 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | packages/app-store/salesforce/lib/CalendarService.ts:75-99 | Salesforce now refreshes its token and writes the credential on every client construction |
| haiku-xhigh | test-debt | CONCERN | packages/app-store/_utils/oauth/parseRefreshTokenResponse.ts | No tests cover the new credential-sync and refresh logic |
