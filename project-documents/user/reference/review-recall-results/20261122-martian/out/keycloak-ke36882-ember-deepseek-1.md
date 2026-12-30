## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 5 findings | $0.0194 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 6 findings | $0.0058 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | documentation-drift | CONCERN | docs/guides/operator/advanced-configuration.adoc:448 | Operator docs claim failure without `rolling-updates`, but no operator code enforces it and the test exempts the default strategy |
| muse-ember | test-debt | CONCERN | quarkus/tests/integration/src/test/java/org/keycloak/it/cli/dist/UpdateCommandDistTest.java\#testFeatureNotEnabled | New exit-code contract (3 = recreate, 4 = feature disabled) is not asserted by tests |
| deepseek4-flash | test-debt | CONCERN | operator/src/test/java/org/keycloak/operator/testsuite/integration/UpgradeTest.java:107-115 | Feature is not enabled for the `null` strategy branch of the operator test helper |
| deepseek4-flash | documentation-drift | CONCERN | docs/guides/operator/advanced-configuration.adoc:446-451 | Operator docs claim the Operator fails without the feature, but no operator code checks or sets it |
| deepseek4-flash | architectural-decay | CONCERN | quarkus/runtime/src/main/java/org/keycloak/quarkus/runtime/cli/command/UpdateCompatibilityCheck.java:46-50 | Feature-gate logic is duplicated in both subcommands instead of living in the shared base class |
| deepseek4-flash | test-debt | CONCERN | quarkus/tests/integration/src/test/java/org/keycloak/it/cli/dist/UpdateCommandDistTest.java:47-50 | Exit-code contract (including the newly added code 4 and the 4→3 renumbering) is not asserted by any test |
