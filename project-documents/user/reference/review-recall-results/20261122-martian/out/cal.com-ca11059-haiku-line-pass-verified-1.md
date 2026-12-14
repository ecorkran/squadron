## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 16 findings | $0.0418 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 9 findings | $0.0097 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 19 → 14 findings | $0.0027 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 4 / disputed 2 / undecided 0 | $0.0336 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 2 / undecided 0 | $0.0401 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0074 |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | apps/web/pages/api/webhook/app-credential.ts | No tests for the new webhook, the helpers, or the sync branch |
| haiku | documentation-drift | CONCERN | .env.example | `.env.example` key-length guidance contradicts the documented requirement |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | security-hygiene | CONCERN | packages/lib/constants.ts:103-104 | `APP_CREDENTIAL_SHARING_ENABLED` evaluates to the encryption key itself | sol-r: The constant contains the key, but current uses only test truthiness; the claimed leak requires hypothetical future code.; opus-high: APP_CREDENTIAL_SHARING_ENABLED` does hold the key value, but every current use only checks whether it is truthy, so behavior is correct; the leak is hypothetical and the type mismatch is a style point. |
| haiku-xhigh | type-contract-debt | CONCERN | packages/app-store/_utils/oauth/parseRefreshTokenResponse.ts:13 | `any` at the helper boundaries hides the contract | sol-r: Weak boundary typing is a maintainability concern, not an independently demonstrated behavior defect.; opus-high: The `any` annotations are a typing and code-quality point; the finding names no runtime defect they cause. |
