## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 11 findings | $0.0311 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 13 findings | $0.0206 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 12 → 10 findings | $0.0011 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | architectural-decay | CONCERN | packages/features/auth/lib/next-auth-options.ts:131 | Backup-code verification logic is duplicated across login and disable, and a parallel legacy modal pair was left behind |
| muse-ember | test-debt | CONCERN | apps/web/playwright/login.2fa.e2e.ts:12 | No tests cover login-with-backup-code or disable-with-backup-code |
| deepseek4-flash | architectural-decay | CONCERN | apps/web/pages/api/auth/two-factor/totp/disable.ts:47 | Backup-code verification logic duplicated across two server handlers |
| deepseek4-flash | test-debt | CONCERN | apps/web/playwright/login.2fa.e2e.ts:116 | New backup-code auth paths are untested and the added e2e assertions are vacuous |
| deepseek4-flash | other | CONCERN | apps/web/components/settings/EnableTwoFactorModal.tsx:283 | `<a>` wraps a `<button>` for the download action |
| deepseek4-flash | performance-resource | CONCERN | apps/web/components/settings/EnableTwoFactorModal.tsx:98 | Blob URL is revoked with stale state, leaking object URLs |
| deepseek4-flash | other | CONCERN | packages/ui/components/form/inputs/Input.tsx:48 | `tabIndex={-1}` on the password visibility toggle removes keyboard access |
