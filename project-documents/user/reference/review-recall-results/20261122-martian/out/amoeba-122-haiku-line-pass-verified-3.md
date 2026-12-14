## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.4158 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0300 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 4 findings | $0.0006 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 1 / undecided 0 | $0.0363 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0669 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0469 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0409 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | FAIL | tests/load | No load test for the Runner's concurrency and environment-layer paths |
| haiku-xhigh | documentation-drift | CONCERN | src/amoeba/runner/faults.py:1 | The `faults.py` module docstring no longer describes the module |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | security-hygiene | CONCERN | src/amoeba/runner/launch.py:214 | Every `sq run` child inherits the whole environment, including the serve token | sol-r: Environment inheritance is intentional for provider credentials; the cited token restriction isolates test subprocesses, not production launches.; opus-high: The slice spec says the child must get the inherited environment, because Squadron's providers read their credentials from it. The harness comment it cites is about test isolation, not a production rule, so the claim describes a hardening suggestion rather than a behavior defect or broken contract. |
| haiku | correctness | CONCERN | tests/runner/test_factory.py\#healthy_sq | PATH prepended with a literal ":" instead of os.pathsep | sol-r: The project explicitly supports only POSIX, where ":" is the correct PATH separator, so these fixtures introduce no behavioral defect.; opus-high: The literal ":" is really in test fixtures only. The stub `sq` setup already assumes POSIX, so this is a consistency and portability point, not a behavior defect in the changed code. |
