## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 21 findings | $0.1658 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0071 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 11 → 10 findings | $0.0008 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | apps/web/pages/api/auth/two-factor/totp/disable.ts:47-66 | Backup-code verification is duplicated between the login path and the disable endpoint |
| haiku-xhigh | test-debt | CONCERN | packages/features/auth/lib/next-auth-options.ts:131 | No tests cover the new backup-code paths |
| haiku-xhigh | test-debt | CONCERN | apps/web/playwright/login.2fa.e2e.ts:53 | The e2e assertion that the 2FA switch is checked always passes |
| haiku-xhigh | other | CONCERN | packages/ui/components/form/inputs/Input.tsx:49 | The reveal toggle is removed from tab order for every password field in the app |
| haiku | test-debt | CONCERN | apps/web/playwright/login.2fa.e2e.ts:50-52 | Playwright assertion on `isChecked()` is not awaited and always passes |
