## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 5 findings | $0.0449 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0041 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 2 → 2 findings | $0.0010 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0119 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.1102 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0137 |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | docs/guides/operator/advanced-configuration.adoc:446-450 | Operator docs say the Operator fails without the feature, but no code enforces this |
| haiku-xhigh | test-debt | CONCERN | quarkus/tests/integration/src/test/java/org/keycloak/it/cli/dist/UpdateCommandDistTest.java:46-50 | The feature-disabled `check` path and the exit codes are untested |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | correctness | CONCERN | quarkus/runtime/src/main/java/org/keycloak/quarkus/runtime/compatibility/CompatibilityResult.java:34-35 | Exit code 4 is reused for "feature disabled" and documented as a rolling-upgrade verdict | sol-r: Codes 3 and 4 distinguish incompatibility from a disabled feature; the explicit feature gate does not itself cause automation to select a recreate upgrade.; opus-high: Exit code 4 is used only for the disabled feature, and the recreate verdict now uses 3, so the two outcomes can be told apart. The docs row for 4 explicitly says the `rolling-updates` feature is disabled. Requiring the feature flag is the intended gating, not a misreported compatibility result. |
