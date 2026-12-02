---
docType: reference
project: squadron
slice: borrowed-public-cases
dateCreated: 20261202
dateUpdated: 20261202
status: complete
---

# Public harness fixtures

Real output of SWE-bench harness 5.0.2 on `sympy__sympy-20590` (dataset
`SWE-bench/SWE-bench_Verified`, revision `78f471bf655a3137b2e8a75af1501690ec009ec3`), captured
20261202 for slice 429 Task 10. Nothing here is invented or edited, except that
`notapplied_run_instance.log` stops before the traceback, which names the machine's home directory.

| File | What it is |
|---|---|
| `row_sympy__sympy-20590.json` | The instance's dataset row, from `export_public_rows.py` |
| `gold_report.json` | `report.json` of a run with the gold patch: resolved |
| `gold_summary.json` | The run summary (`<model>.<run id>.json`) of that run |
| `notapplied_summary.json` | The run summary of a run whose patch did not apply: the instance is in `error_ids` |
| `notapplied_run_instance.log` | That run's `run_instance.log`, holding `>>>>> Patch Apply Failed` |
| `unresolved_report.json`, `unresolved_summary.json` | A patch that applies and changes nothing: the failing test still fails |
| `timeout_summary.json`, `timeout_run_instance.log` | The gold patch with `--timeout 1`: no report, `failure_reasons` says `tests_timed_out`, the log says `Test timed out after 1 seconds.` |

`notapplied_run_instance.log` stops before its traceback and `timeout_run_instance.log` elides
its traceback (marked `...`), because tracebacks name the machine's home directory; the summaries are kept to document the
layout, and `read_reports` reads only reports and logs.

A patch that does not apply leaves **no `report.json`**: the harness raises `EvaluationError`
before it runs any test. That outcome is read from the summary's `error_ids` and the log's
`>>>>> Patch Apply Failed` line. A first attempt with only a changed context line applied anyway,
because the harness's last fallback is `patch --batch --forward --fuzz=5`; the not-applied patch
removes a line that is not in the file, which fuzz cannot absorb.

## Commands

The row, from the repository root:

```
uv run --no-project --with swebench==5.0.2 python -I src/squadron/data/benchmark/export_public_rows.py SWE-bench/SWE-bench_Verified test rows.json
```

Each run, with the working directory a fresh empty directory (`run-gold`, `run-bad`), a dataset
file holding the one row as a JSON list, and a predictions file of one JSON line
(`instance_id`, `model_name_or_path`, `model_patch`):

```
uv run --no-project --with swebench==5.0.2 python -m swebench.harness.run_evaluation --dataset_name <dataset.json> --predictions_path <predictions.jsonl> --run_id <run id> --max_workers 1 --timeout 1800
```

Layout under the working directory: `<model>.<run id>.json` (the summary) and
`logs/run_evaluation/<run id>/<model>/<instance id>/{report.json,run_instance.log,test_output.txt,patch.diff,eval.sh}`.

The gold run took 20 s inside the container (about 25 s with `uv`); the not-applied patch was:

```
diff --git a/sympy/core/_print_helpers.py b/sympy/core/_print_helpers.py
--- a/sympy/core/_print_helpers.py
+++ b/sympy/core/_print_helpers.py
@@ -17,3 +17,3 @@ class Printable:
     this context line is not in the file
-    this removed line is not in the file either
+    replacement line
     nor is this context line
```
