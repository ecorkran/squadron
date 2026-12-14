## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.2149 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0135 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 7 → 5 findings | $0.0007 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | public/app/features/alerting/unified/hooks/useAbilities.ts:287 | Grafana ability hooks duplicate the ruler versions and diverge without explanation |
| haiku-xhigh | performance-resource | CONCERN | public/app/features/alerting/unified/components/rule-viewer/AlertRuleMenu.tsx:57 | Four full ability evaluations per list row |
| haiku-xhigh | test-debt | CONCERN | public/app/features/alerting/unified/components/rules/RulesTable.test.tsx:22 | RulesTable RBAC tests mock hooks the table never calls |
| haiku | test-debt | CONCERN | public/app/features/alerting/unified/rule-list/GrafanaGroupLoader.test.tsx\#GrafanaGroupLoader | Test title promises menu options, but the body only checks that the More button exists |
