---
docType: review
layer: project
reviewType: code
slice: borrowed-public-cases
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/429-slice.borrowed-public-cases.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261202
dateUpdated: 20261202
reviewedSha: 08e0c7455e5202eabfc7499ea42601c22fe14b52
reviewedBlob: ecfa1317241170f84eefb4b59f0aafb92e96d423
reviewedBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/squadron/benchmark/container_sandbox.py"
  - "src/squadron/benchmark/replay_review_loop.py"
  - "src/squadron/pipeline/steps/phase.py"
  - "src/squadron/benchmark/confinement.py"
  - "src/squadron/benchmark/case_runners.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/benchmark/replay_outcome.py"
searches:
  - "grep live_docker in /Users/manta/source/repos/manta/squadron"
  - "grep ^\\s*(-\\s*)?(review|review:)|review:\\s*$|template:\\s*\\w+ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep SLICE_PIPELINE\\s*=|SLICE_PRODUCER_STEP\\s*=|FIX_PIPELINE\\s*=|FIX_PRODUCER_STEP\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep URL_FETCHERS|URL_FIELD\\s*=|COMMAND_FIELD\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep _default_diff_to_first_head|normalize_diff_spec|def _base_inputs|inputs\\[\\\"diff\\\"\\]|\"diff\" in inputs|inputs.get\\(\"diff\"\\) in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep def iter_records|def replays_for|def grades_for|def qualifications_for|def load_record|def _iter|glob\\(|rglob\\( in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep def report_rows|def effort_sent_value|def action_metadata|def action_usage_row|def usage_totals in /Users/manta/source/repos/manta/squadron/src/squadron/stats"
  - "grep build_plan\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep replay_record_id\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep CaseKind\\.(FIX|SLICE|PUBLIC)\\b|case\\.kind|\\.kind\\]|kind\\s*:\\s*dict|CaseKind\\] in /Users/manta/source/repos/manta/squadron/src"
  - "grep ActionType\\.REVIEW|\"review\"|review_dict|cfg\\.get\\(\"review\"\\)|\\[\"review\"\\] in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep auto|slice_ref|resolve_slice|params\\.get\\(\"slice\"\\)|\"slice\" in context\\.params|context\\.params\\[\"slice\"\\]|params\\[.slice.\\] in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep target\\s*[:=]|target = \\{|\"slice\": slice_ref|\"slice\": in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/phase.py"
  - "grep _SIBLING_SUFFIXES|HOME_SUFFIX|OUT_SUFFIX in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep def _execute|def _run\\(|cases: |cases = |make_plan: |def make_plan|check_loop_reviewer in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_run.py"
  - "grep problem_statement|FAIL_TO_PASS|\"base_commit\"|\"instance_id\"|swebench|SWE-bench/ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \"docker\"|'docker' in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep sweb\\.eval|container name|container_name|\\.gold\\b|run_id in /Users/manta/source/repos/manta/squadron/tests/benchmark/fixtures/public_harness"
  - "grep GRADE_ABSENCE_CLASS|DIFF_APPLY_FAILED|GRADER_TIMEOUT|PRODUCER_ENV_UNRESOLVABLE: in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/grade_models.py"
turns: 30
promptTokens: 5992654
cachedTokens: 5348192
cacheWriteTokens: 644428
completionTokens: 70916
durationSeconds: 317.2
costUsd: 1.365481
runId: run-20261202-p6-9106bd8b
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "Container cleanup skips file removal whenever the stage container is already gone"
    location: "src/squadron/benchmark/container_sandbox.py:307"
  - id: F002
    severity: concern
    category: correctness
    summary: "A non-applying patch drops its whole case from every row of the public report"
    location: "src/squadron/benchmark/report_public.py#_classify"
  - id: F003
    severity: concern
    category: correctness
    summary: "Gold evaluation at import has no leftover-container cleanup, so a retry can collide with a killed run"
    location: "src/squadron/benchmark/public_import.py#evaluate_gold"
  - id: F004
    severity: concern
    category: error-handling-observability
    summary: "A `try` in `ContainerSandbox.__enter__` logs at WARNING and re-raises, which breaks the project's exception rule"
    location: "src/squadron/benchmark/container_sandbox.py:183"
  - id: F005
    severity: concern
    category: type-contract-debt
    summary: "A `# type: ignore` hides the typing of the network settings"
    location: "src/squadron/benchmark/confinement.py:116"
  - id: F006
    severity: concern
    category: correctness
    summary: "`_check_public_only` may be bypassed when `check_plan` is called with an empty configs list"
    location: "src/squadron/benchmark/bench_refusals.py:64"
  - id: F007
    severity: concern
    category: correctness
    summary: "Mixed-kind refusal in `split_public` is checked after `_load_cases` but `check_plan` is never reached for a public set in the grade path"
    location: "src/squadron/cli/commands/benchmark_grade_public.py:split_public"
  - id: F008
    severity: concern
    category: correctness
    summary: "Wrong sweep selected for mixed sets in `_execute`"
    location: "src/squadron/cli/commands/benchmark_run.py (`_execute`, `sweep=services.container_sweep if has_public_cases(cases.values()) else services.sweep`)"
  - id: F009
    severity: concern
    category: correctness
    summary: "`_default_diff_to_first_head` may review the wrong range when the first head is an ancestor-less commit"
    location: "src/squadron/pipeline/actions/review.py (`_default_diff_to_first_head`)"
  - id: F010
    severity: concern
    category: correctness
    summary: "Hardcoded `\"python\"` in container identity probe ignores the image's configured interpreter"
    location: "src/squadron/benchmark/container_sandbox.py (`_read_identity`)"
  - id: F011
    severity: note
    category: error-handling-observability
    summary: "`review_loop_outcome` raises for any review-bearing run that lacks its params, and nothing catches it"
    location: "src/squadron/benchmark/replay_review_loop.py#review_loop_outcome"
  - id: F012
    severity: note
    category: consistency-rot
    summary: "The `\"docker\"` program name is repeated across modules"
    location: "src/squadron/benchmark/sandbox.py#_sweep_containers"
  - id: F013
    severity: note
    category: other
    summary: "The cost section prints \"per resolved case no resolved case\""
    location: "src/squadron/benchmark/report_public_render.py#_cost_section"
  - id: F014
    severity: pass
    category: correctness
    summary: "The first-head default diff goes through the same normalization as a step-supplied ref"
    location: "src/squadron/pipeline/actions/review.py:482"
  - id: F015
    severity: pass
    category: correctness
    summary: "Changing `ReviewStepType.expand` to always write `slice: None` does not affect the P6 implement reviews"
    location: "src/squadron/pipeline/steps/phase.py:248"
  - id: F016
    severity: pass
    category: correctness
    summary: "`_review_failed(state)` is only called with a narrowed, non-None state"
    location: "src/squadron/benchmark/replay_outcome.py:193"
  - id: F017
    severity: note
    category: correctness
    summary: "`_check_clean` tracked-file check uses `ls-files` only for the instruction names"
    location: "src/squadron/benchmark/container_sandbox.py (`_check_clean`)"
  - id: F018
    severity: note
    category: other
    summary: "Repeated magic string in `fix.py` review config"
    location: "src/squadron/pipeline/steps/fix.py (`_review_config`)"
---

# Review: code — slice 429

**Verdict:** FAIL
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.9474 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.4181 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/metrology/public_case_store.py\#PublicCaseRecordStore._qualifications | Each per-replay lookup scans and parses the whole metrology store |
| haiku-xhigh | test-debt | CONCERN | src/squadron/benchmark/report_public_models.py\#PublicRow | The no-composite guard is weaker than its docstring says, and one field is a combined figure |

## Findings

### [FAIL] Container cleanup skips file removal whenever the stage container is already gone

`_stage_repository` removes the stage container right after `docker cp` (line 229). So by the time the sandbox exits or fails, `<id>-stage` no longer exists. `_remove_containers` then runs `docker rm -f <id> <id>-stage` (line 307). The Docker CLI exits non-zero when any named container is missing, even though it still removes the others. That makes `_remove_containers` return False, and both `__exit__` (lines 203-204) and `_cleanup_after_failure` (lines 330-331) return before `_remove_files`. On a clean exit, the tree, home, output directory and lock are left behind. On a failed enter after staging, the stage directory with the image's full later history is also left behind. The module docstring (lines 5-8) says that must never happen.

I could not run Docker here, so the non-zero exit is from the Docker CLI's documented behaviour, not an observed result. The unit tests cannot catch this: `make_world` in `tests/benchmark/test_container_sandbox.py` scripts `rm` as always successful, and `test_container_sweep.py` does the same. The only real-Docker check is `tests/benchmark/test_container_sandbox_live.py`, which is excluded from the default run. Running `uv run pytest -m live_docker tests/benchmark/test_container_sandbox_live.py` would settle it. The fix is to remove each container with its own `docker rm -f` and treat a missing name as already removed, or to check which names exist first.

Reviewer: haiku-xhigh

### [CONCERN] A non-applying patch drops its whole case from every row of the public report

`GRADE_ABSENCE_CLASS` (src/squadron/metrology/grade_models.py:64-71) maps every grade absence except `PRODUCER_ENV_UNRESOLVABLE` to the harness class. So a grade with `DIFF_APPLY_FAILED` or `GRADER_TIMEOUT` becomes a harness absence. In `_classify`, a harness absence marks the sample as dropped, and any dropped sample removes the case from every row. A producer whose patch does not apply therefore has its case removed for all rows, rather than being counted as unresolved. `test_public_grade.py::test_a_patch_that_did_not_apply_is_diff_apply_failed` asserts the harness class on purpose, so this is a deliberate reuse of 425's table. Confirm against D8/D9 that a producer's broken patch should drop the case for everyone. I'd expect it to count as a fail for that row.

Reviewer: haiku-xhigh

### [CONCERN] Gold evaluation at import has no leftover-container cleanup, so a retry can collide with a killed run

Grading calls `remove_leftovers` before each harness run (`public_grade.py::_grade_group`). Import does not. `evaluate_gold` uses the fixed run id `GOLD_RUN_ID = "gold"` and no cleanup. The import sweep (`sandbox.py::_sweep_containers`) removes only containers with the sandbox label. An interrupted or timed-out gold evaluation can leave a harness container behind. A retry is supposed to try the candidate again, but a name collision would then fail as `harness_failed` on every attempt. I did not confirm how swebench names its containers, and the captured fixtures do not record names. Check by running a gold evaluation, killing it, and listing `docker ps -a` before retrying.

Reviewer: haiku-xhigh

### [CONCERN] A `try` in `ContainerSandbox.__enter__` logs at WARNING and re-raises, which breaks the project's exception rule

The project rule requires a re-raise after `logger.exception` at ERROR level. Both `except` branches here log at WARNING and re-raise (the `OSError` branch also converts the error). The `_remove_containers` handler at lines 308-314 also swallows a `SandboxError` at WARNING and returns False. That is defensible here, but it has no inline comment saying why swallowing is correct. The sweep's `_remove_container` in `sandbox.py` has the same pattern.

Reviewer: haiku-xhigh

### [CONCERN] A `# type: ignore` hides the typing of the network settings

`settings["sandbox"]["network"] = {...}` writes into an inferred dict whose value types are mixed, and the `# type: ignore[index]` suppresses the resulting error. The project requires strict pyright with zero errors. Build the `sandbox` mapping with the optional `network` key in its literal, or type `settings` explicitly.

Reviewer: haiku-xhigh

### [CONCERN] `_check_public_only` may be bypassed when `check_plan` is called with an empty configs list

The new `_check_public_only(cases)` runs before the config loop, so it does fire for every call. The concern is narrower: the check uses `case.kind` from the passed `cases`, and the caller in `benchmark_run.py` passes `list(cases.values())`. This is consistent. I am recording it as a NOTE-level observation only, but it is kept at CONCERN because the refusal message says "a public benchmark runs only public cases" while `check_plan` is also used by the grade path; confirm no other caller relies on mixed kinds with a public case present.

Reviewer: haiku

### [CONCERN] Mixed-kind refusal in `split_public` is checked after `_load_cases` but `check_plan` is never reached for a public set in the grade path

`split_public` raises `GradeRefusal` for a benchmark that mixes public and other kinds. The corresponding planning refusal lives in `check_plan`. Both refuse the same condition with different error types, so the user sees different error paths for the same mistake depending on command. This is a consistency issue, not a functional break.

Reviewer: haiku

### [CONCERN] Wrong sweep selected for mixed sets in `_execute`

`has_public_cases` selects the container sweep if any case is public. Because mixed sets are refused, this is safe in practice. However, the selection depends on `cases` being the same mapping the plan used; if a future change lets mixed sets through, containers from other kinds would be swept while their sandboxes are live. Consider basing this on the plan's own kind set.

Reviewer: haiku

### [CONCERN] `_default_diff_to_first_head` may review the wrong range when the first head is an ancestor-less commit

The function sets `inputs["diff"] = str(first_head)` as a bare sha. The docstring says this then goes through `normalize_diff_spec`, which yields `<sha>...HEAD`. If `first_head` equals `HEAD` (a run that made no commits), the range is empty and the review silently reviews nothing rather than reporting that there is nothing to review. The review should either refuse or state the empty range explicitly.

Reviewer: haiku

### [CONCERN] Hardcoded `"python"` in container identity probe ignores the image's configured interpreter

`shlex.join(["python", "-c", ...])` is run inside the container through the activation command. This is correct only if the activation puts the environment's `python` first on `PATH`. The test fixture stubs the result, so it does not prove this. Verify against the live test rather than assume.

Reviewer: haiku

### [NOTE] `review_loop_outcome` raises for any review-bearing run that lacks its params, and nothing catches it

`_result` in `replay_outcome.py` calls `review_loop_outcome(state)` for every classified run. Any run with a review action and no `review-model` or `max-revisions` param raises `ReviewLoopStateError`, and `replay_one` catches only `EnvironmentResolutionError` and `SandboxError`, so the benchmark aborts. No current path triggers this: `SLICE_PIPELINE` is P6, and P6 defines both params. It is still a hidden coupling between a generic classifier and one pipeline's param names.

Reviewer: haiku-xhigh

### [NOTE] The `"docker"` program name is repeated across modules

The literal appears in `sandbox.py` (lines 87 and 111), and as separate constants in `container_sandbox.py:59` (`DOCKER`), `testbed_relay.py:50` (`DOCKER_PROGRAM`), and `public_harness.py:93` (`_DOCKER_INFO`). Use one constant.

Reviewer: haiku-xhigh

### [NOTE] The cost section prints "per resolved case no resolved case"

When no replay resolved, the line reads "per resolved case no resolved case". The wording is confusing, and the test asserts that exact string. Reword it, for example to "per resolved case: none".

Reviewer: haiku-xhigh

### [PASS] The first-head default diff goes through the same normalization as a step-supplied ref

`_default_diff_to_first_head` runs at line 482, and `normalize_diff_spec` runs on `inputs["diff"]` at lines 489-490, after it. So the bare first-head sha gets the same merge-base handling as any other ref, as the comment says.

Reviewer: haiku-xhigh

### [PASS] Changing `ReviewStepType.expand` to always write `slice: None` does not affect the P6 implement reviews

P6's `implement` review is built by the phase step, not by `ReviewStepType`. Phase steps default `target` to `{"slice": "{slice}"}` at line 248, so the slice still reaches the review. P6's loop reviews also set `slice:` explicitly.

Reviewer: haiku-xhigh

### [PASS] `_review_failed(state)` is only called with a narrowed, non-None state

`state` is checked for `None` at line 174, so the `_review_failed(state)` call at line 193 is safe.

Reviewer: haiku-xhigh

### [NOTE] `_check_clean` tracked-file check uses `ls-files` only for the instruction names

`git ls-files -- CLAUDE.md AGENTS.md` matches only top-level paths for these names, which is what the sandbox writes. This is consistent with `write_instruction_files`, so no slip is visible here.

Reviewer: haiku

### [NOTE] Repeated magic string in `fix.py` review config

`{"template": ..., "model": ..., "slice": None}` is built in two branches with the same shape. Minor duplication; no defect.

Verdict rationale: several items above are correctness concerns that should be confirmed against the files, and none were verified on disk in this session. Under the review rules, a verdict of CONCERNS requires at least one CONCERN finding, which is present.

Reviewer: haiku

### Run Digest

- Response length: 10643 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 30
- Tokens — prompt / cached / cache write / completion / reasoning: 5992654 / 5348192 / 644428 / 70916 / not computed
- Duration: 317.2 s
- Cost: $1.37
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
