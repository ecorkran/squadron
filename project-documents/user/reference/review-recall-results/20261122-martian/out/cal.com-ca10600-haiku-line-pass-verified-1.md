## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.0434 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0061 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 9 → 8 findings | $0.0007 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 4 / disputed 1 / undecided 0 | $0.0319 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0474 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0167 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0254 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | packages/features/auth/lib/next-auth-options.ts:131-156 | Backup-code verification is duplicated in two endpoints |
| haiku-xhigh | test-debt | CONCERN | packages/features/auth/lib/next-auth-options.ts:131 | No tests cover the new authentication paths |
| haiku-xhigh | other | CONCERN | packages/ui/components/form/inputs/Input.tsx:47-51 | Password show/hide toggle removed from keyboard tab order for every PasswordField |
| haiku-xhigh | other | CONCERN | apps/web/components/auth/BackupCode.tsx:13-26 | Backup code input has no accessible name |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | type-contract-debt | CONCERN | apps/web/components/settings/EnableTwoFactorModal.tsx:64 | `useState([])` loses the element type | sol-r: The inferred never[] is a typing concern here, with no demonstrated runtime defect or loss of string checking in formatBackupCode.; opus-high: This only affects TypeScript type-checking and changes nothing at runtime; the codes are strings either way. Also, line 95 maps `body.backupCodes` (typed `any`), not the state. |
| haiku | correctness | CONCERN | apps/web/components/auth/BackupCode.tsx:22-23 | The minLength attribute does not match its comment | sol-r: The bounds allow both valid code formats, and the server rejects invalid codes after stripping dashes; the comment mismatch is not a behavior defect.; opus-high: The comments are accurate: min 10 lets users type the code without the dash and max 11 allows the dashed form. A 10-character dashed value only passes the browser's loose check and would still fail server-side verification, and raising the minimum to 11 would wrongly reject valid undashed codes. |
