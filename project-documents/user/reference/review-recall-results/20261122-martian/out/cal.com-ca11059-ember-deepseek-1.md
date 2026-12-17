## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 12 findings | $0.0187 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 14 findings | $0.0249 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 20 → 13 findings | $0.0039 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | test-debt | CONCERN | apps/web/pages/api/webhook/app-credential.ts\#handler | No tests cover the new webhook, crypto decrypt path, or token-refresh helpers |
| deepseek4-flash | test-debt | CONCERN | unverified | New webhook and OAuth wrapper ship without tests |
