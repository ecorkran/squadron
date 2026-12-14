## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 16 findings | $0.5806 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0121 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 9 findings | $0.0010 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 5 / disputed 1 / undecided 0 | $0.0676 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0223 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0322 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0747 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | test/unit/scripts/test_cutover_304_first_purchase.py\#test_an_open_gate_issue_stops_before_the_install_and_writes_nothing | The "writes nothing" gate tests cannot fail |

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | type-contract-debt | CONCERN | test/unit/scripts/test_purchase_verdicts.py:76 | A test helper's return annotation contradicts its use | sol-r: The annotations do not cause a runtime behavior defect, and calls through ModuleType are dynamically typed.; opus-high: The annotations are as described, but this is a type-hint issue in a test helper and not a behavior defect. |
| haiku | correctness | CONCERN | scripts/cutover_304_evidence.py\#_family_evidence | Per-product coverage entries are passed where a whole coverage document is expected | sol-r: Coverage JSON nests `volume_checks` inside each product entry, so `_family_evidence` passes the correct object.; opus-high: volume_checks` is a field of each product entry (`TickCoverage` in `tick_coverage.py:63`, and the integration tests read `body["products"][0]["volume_checks"]`), so passing each entry from `doc["products"]` to `over_sessions` is correct. |
