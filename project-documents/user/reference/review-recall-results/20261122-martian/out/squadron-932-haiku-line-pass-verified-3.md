## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.3135 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0165 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 7 → 7 findings | $0.0007 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 3 / disputed 2 / undecided 0 | $0.0736 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 2 / undecided 0 | $0.1233 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 2 / undecided 0 | $0.0349 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 2 / undecided 0 | $0.0510 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | src/squadron/pipeline/sdk_session.py:215 | No load-tier test for the new background-wait path |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | error-handling-observability | CONCERN | src/squadron/pipeline/sdk_session.py:333-341 | The background-stop catch is blanket, logs, and continues without re-raising | sol-r: The catch implements documented best-effort cleanup; the finding alleges a coding-rule violation rather than a separate behavior defect.; opus-high: The catch-and-log in `_stop_background` is deliberate best-effort cleanup. Following the project's exception rule is a style and compliance point, not a behavior defect. |
| haiku-xhigh | correctness | CONCERN | src/squadron/server/routes/agents.py:49-59 | `sq serve` SDK agents reach the SDK with settings unset, against the stated policy | sol-r: Server agents are an explicitly preserved exception, and the cited routes were not changed.; opus-high: server/routes/agents.py` was not touched by the change. The change deliberately leaves `sq serve` as the exception (D10, noted at `core/models.py:110` and `provider.py:82`), so this is intended behavior, not a regression. |
| haiku | type-contract-debt | CONCERN | tests/pipeline/conftest.py\#scripted_session | Test fixtures return `object`, which forces casts at call sites and breaks strict pyright on `with` usage | sol-r: Pyright includes only `src`, not `tests`, and these annotations cause no runtime behavior defect.; opus-high: scripted_session` and `failing_reconnect_patch` are annotated `-> object` (`tests/pipeline/conftest.py:196` and `:208`), but that is a static typing complaint about test helpers, not a behavior defect. |
| haiku | correctness | CONCERN | tests/config/test_keys.py\#TestPipelineConfigKeys | New config test calls `get_typed_config` without an import visible in the hunk | sol-r: The module explicitly imports `get_typed_config` from `squadron.config.manager`.; opus-high: get_typed_config` is already imported at module level in `tests/config/test_keys.py:10`, so the test cannot fail with `NameError`. |
