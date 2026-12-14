## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.1078 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0054 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 6 findings | $0.0005 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 3 / disputed 2 / undecided 0 | $0.0194 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 2 / undecided 0 | $0.0843 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0030 |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | packages/app-store/googlecalendar/lib/CalendarService.ts:1023-1024 | Unexplained write on every Google webhook |
| haiku-xhigh | test-debt | CONCERN | packages/trpc/server/routers/viewer/calendars/deleteCache.handler.ts | New behavior has no tests |
| haiku-xhigh | dependency-config-debt | CONCERN | packages/features/apps/components/CredentialActionsDropdown.tsx:6 | Undeclared dependency in packages/features |
| haiku-xhigh | architectural-decay | CONCERN | packages/features/apps/components/CredentialActionsDropdown.tsx:53-65 | Duplicates DisconnectIntegration and drops its delegation guard |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | security-hygiene | CONCERN | packages/trpc/server/routers/viewer/calendars/deleteCache.handler.ts:17-22 | deleteCache loads the full credential row, including its secret `key` | sol-r: Loading an unused secret field without returning or exposing it does not establish a behavior defect.; opus-high: The handler loads the whole credential row, including `key`, but only checks that it exists and never returns it, so nothing leaks; this is a hygiene/style point, not a behavior defect. |
| haiku-xhigh | correctness | CONCERN | packages/platform/atoms/selected-calendars/wrappers/SelectedCalendarsSettingsWebWrapper.tsx:122-133 | Error-state branch loses its remove action when `disableConnectionModification` is set | sol-r: Honoring `disableConnectionModification` in the error branch enforces the restriction rather than establishing a defect.; opus-high: Hiding "remove" in the error branch when `disableConnectionModification` is set is what that flag is for and matches the list branch, so it is not a defect. |
