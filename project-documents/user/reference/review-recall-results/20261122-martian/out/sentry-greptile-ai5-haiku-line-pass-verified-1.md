## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 22 findings | $0.6124 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.1938 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 14 → 11 findings | $0.0017 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 5 / disputed 2 / undecided 0 | $0.0641 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 2 / undecided 0 | $0.1024 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0111 |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/sentry/replays/endpoints/project_replay_summarize_breadcrumbs.py:69-77 | Snuba query runs even when error context is disabled |
| haiku-xhigh | other | CONCERN | src/sentry/projectoptions/defaults.py:205 | Default Autofix tuning changes for projects without a stored value |
| haiku-xhigh | architectural-decay | CONCERN | src/sentry/integrations/github/integration.py:394 | Dead `format_comment_subtitle` in both PR-comment integrations |
| haiku-xhigh | other | CONCERN | static/app/components/events/groupingInfo/groupingVariant.tsx:100-127 | Grouping info loses the variant "Type" row with no spec update |
| haiku | test-debt | CONCERN | static/app/views/explore/contexts/pageParamsContext/visualizes.spec.tsx | Test name says "bar charts" but the assertions expect line charts |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | correctness | CONCERN | static/app/components/feedback/list/useFeedbackSummary.tsx:65 | Feedback summary renders an empty box on backend failure | sol-r: Backend failures return HTTP 500, and the only `success: false` response has zero feedbacks and is hidden.; opus-high: The backend never sends `success: false` with `numFeedbacksUsed > 0`: the too-few case sends 0, and generation errors return a 500 that sets `isError`, so the empty box can't appear. |
| haiku-xhigh | error-handling-observability | CONCERN | src/sentry/integrations/source_code_management/commit_context.py:584-597 | Environment lookup swallows real failures at INFO | sol-r: Omitting optional environment information on failure is an explicit logged fallback; the finding otherwise requests logging and performance improvements.; opus-high: The catch is a deliberate fallback that still logs the error, so changing the log level and adding tracebacks is an observability preference; the nodestore-call point names no actual failure. |
