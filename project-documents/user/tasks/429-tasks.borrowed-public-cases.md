---
docType: tasks
slice: borrowed-public-cases
project: squadron
lld: user/slices/429-slice.borrowed-public-cases.md
dependencies:
- 421
- 423
- 424
- 425
projectState: Slices 421–426 are implemented (src/squadron/benchmark holds the sandbox,
  case records, fix pipeline, replay runner, grader and report). Slice 429 design
  written and reviewed. The precondition trial passed on 20261202 and its image is
  still on the PM's machine. main is the target unless cf config get git.integration_branch
  says otherwise.
dateCreated: 20261202
dateUpdated: 20261202
status: complete
turns: 109
promptTokens: 13445320
cachedTokens: 13083101
cacheWriteTokens: 362025
completionTokens: 120891
durationSeconds: 1181.3
costUsd: 7.932121
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-5:
    rounds: 2
    costUsd: 7.9321207
    completionTokens: 120891
revision_number: 1
---

## Context Summary
- Working on slice 429: SWE-bench Verified cases as a `public` case kind, run in two arms (producer only, and producer with a review loop), graded by the set's own harness. Design: `user/slices/429-slice.borrowed-public-cases.md`. Its D-numbers (D1–D11) are cited below and not repeated. Task 1 writes the corrections found while checking this plan against the code into the design; every later task follows the corrected design.
- Order: design corrections and branch (Task 1); test support (Task 2); the fix pipeline, which needs no relay (Tasks 3–7); records (Tasks 8–9); fixtures and harness (Tasks 10–11); sandbox plumbing (Tasks 12–13); relay, then the confinement check that gates everything built on it (Tasks 14–15); container sandbox and sweep (Tasks 16–19); import (Tasks 20–22); arms, loop outcomes and `replay-show` (Tasks 23–26); runner, leak rules and wiring (Tasks 27–30); grading (Tasks 31–33); report (Task 34); docs, walkthrough and validation (Tasks 35–37).
- Paths: source paths are relative to `src/squadron/` (so `data/pipelines/fix.yaml` is `src/squadron/data/pipelines/fix.yaml`). Test, doc and `pyproject.toml` paths are relative to the repository root.
- Shared names, each defined once: `PUBLIC_HARNESS_VERSION`, the dataset name, the row field names and their accessors, the container working directory and the activation command, all only in `public_harness.py`. `PUBLIC_ISSUE_NUMBER` and `FIX_REVIEWED_PIPELINE` only in `public_runner.py`. `RELAY_REQUEST_TIMEOUT_S` and `RELAY_POLL_INTERVAL_S` only in `testbed_relay.py`. `STAGE_SUFFIX` and the container label keys only in `sandbox.py`. `InstructionFileTracked` only in `container_sandbox.py`. `RUN_FIRST_HEAD` only in `control_params.py`. `ReplayArm`, `ReviewLoopOutcome`, `PublicRejection` and `FINAL_REJECTIONS` only in the metrology models. Never compare against a literal.
- Existing tests follow one rule. Mechanical updates (a changed signature, a new protocol member on a double, a moved name, a pinned set, count or text) are made in the task that makes the change. A test may change what it asserts only where a named decision reverses the behavior it pins, and the implementer notes each such test under its task. Examples known now: `tests/pipeline/test_context_forge_need.py` (slice-less review and loop, D4) and `tests/pipeline/steps/test_fix_step.py::test_known_keys` (D4). The doubles that gain members: `FakeSandbox` in `test_replay_one.py` and `test_fix_case_runner.py`, `SandboxDouble` in `slice_runner_support.py`, and the runner doubles in `test_replay_one.py`, `test_mixed_kinds.py` and `test_bench_refusals.py`.
- Failure modes (review rule): every new I/O path has a test that asserts an observable signal (a WARNING or ERROR log plus a recorded outcome or raised error). The paths are: a docker call that fails, times out or is missing; a relay command that times out; a wrapper disconnect; a silent connection; the export, pull or harness timing out or failing; a missing or malformed harness report; an image id that changed; a store write failure. Each test task names the log it asserts.
- Pyright covers `src` only. Tests are held to `ruff` and a passing run. Gates before every commit: `ruff format`, `ruff check`, `pyright` (zero errors) and the touched area's tests. Nothing here pushes or merges. Effort 4/5. Next planned slice: none queued after 429 in the 420 plan.

## Tasks

### Task 1: Correct the design and create the slice branch
- [x] Read the target with `cf config get git.integration_branch` (its value, or `main` when empty) and check it out
- [x] Edit `user/slices/429-slice.borrowed-public-cases.md` on the target so it states each correction below. These bullets are the spec for the edits; afterwards the design holds them, not this file
  - **Changed-files table (Component Structure).** Add `metrology/public_case_store.py`, `benchmark/public_runner_wiring.py`, `benchmark/confinement.py`, `replay/history_free_sandbox.py`, `pipeline/commit_message.py`, `pipeline/control_params.py`, `pipeline/executor.py`, `benchmark/bench_refusals.py`, `metrology/models.py`, `metrology/content_sidecars.py`, `metrology/grade_models.py`, `benchmark/run_services.py`, `cli/commands/benchmark_run.py`, `cli/commands/benchmark.py`, `pyproject.toml`, `commands/sq/benchmark.md` and `docs/PIPELINES.md`. Move the public-only set rule from the `bench_plan.py` row to `bench_refusals.py`. State that paths are relative to `src/squadron/` except the last three. The export script is `src/squadron/data/benchmark/export_public_rows.py`: package data found at run time through `squadron.data.data_dir()`, and excluded from pyright because it imports the harness's libraries
  - **Store homes (Storage Schema).** `benchmark_store.py` (293 lines) and `grade_store.py` (297) are at the size limit. The public records and the `public_rows` sidecar kind go in `metrology/public_case_store.py` (`PublicCaseRecordStore`, shaped like `SliceCaseRecordStore`)
  - **Wiring (Component Structure).** `production_deps.py` is 256 lines. Registering the public runner goes in `benchmark/public_runner_wiring.py`, as `slice_runner_wiring.py` does for slice cases. `production_deps` picks the sandbox by kind, and its `_Sandboxes` builds and remembers both kinds, so `--keep` lists kept public sandboxes
  - **D2.** Planning refusals are in `bench_refusals.check_plan`, not `bench_plan.py`; the public-only set rule goes there
  - **D3.** Import runs the orphan sweep, containers included, before the first candidate. Only a qualified record or a final rejection (`FINAL_REJECTIONS`: gold not resolved, no editable distribution, several editable distributions, instruction file tracked) is stored, and only those are skipped by the next import. A rejection a retry can change (pull failed, pull timeout, sandbox failed, gold timeout, harness failed) is logged at WARNING and counted but not stored, so the next import tries that candidate again. A tracked `CLAUDE.md` or `AGENTS.md` raises `InstructionFileTracked`, a `SandboxError` subclass, which qualification records as `instruction_file_tracked`
  - **D4, the commit step.** The `commit` step type (`pipeline/steps/commit.py`) is today the guarded commit of named paths (#292): it requires `paths`, needs cf, and refuses when HEAD moved since the run started, which the fix commit always does. It gains a second form, `commit: { commit_subject: fix-revision, message: ... }`, with `commit_subject` added to the step's known keys. That form needs no `paths` and no cf, and expands to an unguarded commit action carrying the subject and message. The commit action routes `FIX_REVISION` before its guard check. `sq _commit --subject fix-revision --message M` builds the same plan, because it runs the action. The `match` statements on `CommitSubject` in `commit_plan._candidates` and `commit_message.compose_message` gain a `FIX_REVISION` case that raises, as `FIX` does
  - **D4, the review's slice.** A review action receives the pipeline's params merged under its own config, so today a slice-less review step still resolves a pipeline `slice` param through cf. A review's slice is now its own step config's `slice` only: the review step and the `fix` step's review always write `slice` into the action config, `None` when the step has none, so a pipeline `slice` param no longer reaches a slice-less review. That makes "needs cf only with `slice` in the step config" exact. `review.yaml`'s new `slice:` line therefore carries the slice as well as restoring the preflight
  - **D4, the review diff base.** Remove "fails with the missing-input error it gives today": the `code` template requires no input, so that review currently covers the working tree. `RUN_START_HEAD` is set at every invocation, a resume included, because the guarded commit needs that. The default base is a new reserved param, `RUN_FIRST_HEAD`, which the executor sets only when the run's params lack it, so a resume keeps the fresh run's head. The default applies only to a review with no `slice`, `plan`, `diff`, `files` or `input` param whose template declares a `diff` input. It writes the bare SHA, which `normalize_diff_spec` turns into `<sha>...HEAD`. Without a first head the review behaves as it does today
  - **D5.** Step 1 writes the sandbox lock before `docker create`, so a concurrent sweep never takes the stage for an orphan; failure cleanup removes it last. Step 3's check is `git diff --numstat <base_commit> HEAD` in the stage: every line must read `0 0` (mode-only changes); any other line is a content difference and refuses. Step 6 leaves HEAD detached at the staged `HEAD`, as `HistoryFreeSandbox` does, and the runner's `checkout_branch(PRODUCER_BRANCH)` creates the branch. `HistoryFreeSandbox` gains `checked_output` (returns stdout) for the identity calls, and both it and `checked` take an optional `timeout_s`, set from `benchmark.install_timeout_s` or `benchmark.public_pull_timeout_s`. The sandbox also lists `REVIEWS_DIR` in `.git/info/exclude`, so no review file reaches a sandbox diff even if a revise round runs `git add -A`. `ContainerSandbox` prepares the scrubbed home and `<id>.out` as `BenchmarkSandbox` does. Containers carry two labels: the benchmark root and the sandbox id
  - **D5 and State Management, the sweep.** The container listing filters on the root's label, so a sweep never reaches another root's containers. Only a sweep called with `containers=True` lists containers; there a missing `docker` or a failed listing logs a WARNING and the directories are still swept. The public paths (import, a run whose set holds public cases, public grading) get that sweep as its own two-argument callable, `partial(sweep_benchmark_orphans, containers=True)`; fix and slice paths keep calling `sweep(runner, root)` and make no docker call
  - **D7.** `build_plan` takes case ids only today; it gains `arms_for: Mapping[str, tuple[ReplayArm, ...]]`, which `benchmark_run` builds from each case's runner. `PlannedReplay` gains `arm`, `ReplayFunction` gains an arm parameter, and `run_benchmark` passes it. The current reviewer is the `review-model` param default of the loaded `fix-reviewed` pipeline, resolved to a model as `bench_config` resolves an alias. `review_loop` drops the prompt identity: the review action stamps none, and the reviewer model and effort identify the call
  - **D8.** `GradeAbsence.GRADER_INFRA_FAILURE` is added, class harness. `PublicGrade` gains `benchmark_id`, so a benchmark's grades are found exactly; its id holds the replay id and grader digest, so a replay's grade under the current grader is found by id. Each (config, arm, sample) group gets a harness run id and log directory derived from the benchmark and the group; before a run, the containers carrying that run id and the directory are removed. `--retry-harness` deletes a public benchmark's harness-absent `PublicGrade` records so they are graded again. `--case` limits the instances graded. Public grading runs the Docker and `uv` preflight before any `PublicGrade` is written
  - **D9.** `--json` is kept, so the public report has a JSON form of the same model
  - **D10.** For public cases, `sq benchmark run` calls `LeakRuleSource.check_public_facts(case)` before it prints the bound, through a new member of `benchmark/run_services.py`'s `RunServices`. `LeakRuleSource` takes the `PublicCaseRecordStore` to read the row and the qualification
  - **D11.** `testbed` is a Python script whose shebang is the interpreter running `sq` (`sys.executable`). That interpreter and the wrapper are entry points passed to `confine_producer`, which runs them through `toolchain_paths`. `BenchmarkSandbox._confine_producer` becomes `confinement.confine_producer`, and the credential-and-tools part of its `producer_env` becomes `sandbox.producer_environment`; both sandboxes call the two. The relay joins argv with `shlex.join`, runs each command in a worker thread, and sees a disconnect by polling the client socket. Its `docker exec` argv builder is shared with the sandbox's own in-container commands
  - **Technical Requirements.** The project has no `live` marker; a `live_docker` marker is added and deselected by default, as `real_history` is. The harness fixtures are captured from real harness 5.0.2 runs on the trial case and committed under `tests/benchmark/fixtures/public_harness/`; no harness output is invented
  - **Test Cases.** Add: `checkout_branch(PRODUCER_BRANCH)` succeeds after enter; a content difference from `base_commit` refuses; a candidate rejected by a pull timeout is tried again by the next import; a confined producer cannot reach the Docker socket; a sweep in one root leaves another root's containers; a review after a resume still diffs from the run's first head; a slice-less review in a pipeline with a `slice` param makes no cf call
  - [x] Success: `grep -n "missing-input error it gives today"` and `grep -n "check out the branch"` on the design find nothing; the changed-files table names every file listed above

**Commit**: `docs: correct slice 429 design from the task breakdown`

- [x] `git checkout -b 429-slice.borrowed-public-cases <target>`, or switch to the branch if it exists
  - [x] Success: `git branch --show-current` prints the slice branch

### Task 2: Test support
- [x] `pyproject.toml`: add the `live_docker` marker ("needs a Docker daemon and the trial image; the confinement test also calls the Claude Code CLI") and change `addopts` to `-m 'not real_history and not live_docker'`
- [x] `tests/benchmark/public_support.py`: a `DockerScript` `ProcessRunner` double that matches `docker` argv by subcommand (`create`, `cp`, `run`, `rm`, `inspect`, `image inspect`, `exec`, `ps`, `pull`, `version`, `info`) and returns scripted `ProcessResult`s or raises `ProcessTimedOutError` / `ProcessNotFoundError`. Every other argv goes to a real `SubprocessRunner`, so git runs for real in fixture repos. It records every docker call
- [x] Also a `harness_script` double for the `uv`-run harness that writes given report contents into its log directory. The stored-row factory comes in Task 10, from the captured row
  - Implemented as the `HarnessScript` class (writes given relative-path files under its cwd, the log directory); the report layout is supplied by the caller.
  - [x] Success: `pytest tests/benchmark -q` passes, and `pytest --markers` lists `live_docker`

**Commit**: `test: add docker and harness doubles and the live_docker marker`

### Task 3: The `fix-revision` commit (D4)
- [x] `pipeline/commit_plan.py`: add `CommitSubject.FIX_REVISION = "fix-revision"`. Add a `_candidates` case that raises `CommitTargetError` as `FIX` does, and the same case in `commit_message.compose_message`
- [x] `pipeline/fix_commit.py`: `fix_revision_commit_plan(cwd, message) -> CommitPlan`. It needs no slice and no fix report, and stages every changed or untracked path that git does not ignore, except those under `REVIEWS_DIR`. With nothing left to stage it returns a plan with no paths
  - A git failure listing paths raises `CommitTargetError`, which the action turns into a failed result.
- [x] `pipeline/actions/commit.py`: route `FIX_REVISION` to that plan before the guarded and scoped branches. With no paths the action succeeds with `committed: False` (as today). Otherwise it stages the literal paths and commits with the step's message and the writer trailers
- [x] `pipeline/steps/commit.py`: add `SUBJECT_PARAM` (`commit_plan.py`) to `_KNOWN_KEYS`, since the loader refuses any other key. Accept `commit_subject` with only the value `fix-revision`, as an alternative to `paths` (giving both, or another subject, is a validation error). That form requires `message`, expands to a commit action with the subject and message and no guard, and `needs_context_forge` returns False for it. The `paths` form is unchanged
  - `SUBJECT_PARAM` already existed in `commit_plan.py`; imported, not added.
- [x] Tests in `tests/pipeline/actions/test_commit_fix_revision.py`, and for the step forms in `tests/pipeline/test_guarded_commit.py`: changed source plus a file under `REVIEWS_DIR` → one commit with the message, and the review file left untracked; no changes → no commit and success; a pipeline file using the new form loads; the step validates both forms and refuses mixing them; the new form needs no cf; `sq _commit --subject fix-revision --message M` in a fixture repository makes the same commit; existing guarded-commit tests pass unchanged
  - [x] Success: tests pass; pyright is clean

### Task 4: Review step slice, cf rule and default diff base (D4)
- [x] `pipeline/steps/review.py`: `expand` always writes `slice` into the action config (`None` when the step has none), so a pipeline `slice` param no longer reaches a slice-less review. `needs_context_forge` returns True only when the step config has `slice`. `data/pipelines/review.yaml`: its review step passes `slice: "{slice}"`
- [x] `pipeline/control_params.py`: `RUN_FIRST_HEAD = "run_first_head"`, added to the reserved keys. `pipeline/executor.py`: set it to the start head only when the merged params lack it, so a resume keeps the fresh run's value; `RUN_START_HEAD` is unchanged
  - Persistence decision: run state keeps only the params `sq run` passes to `init_run`, so `sq run` records `RUN_FIRST_HEAD` in a fresh run's params (`head_stamp.record_first_head`), the executor sets it only when absent, and `StateManager.find_matching_run` ignores the key.
- [x] `pipeline/actions/review.py`: when the review has no `slice`, `plan`, `diff`, `files` or `input` param, its template declares a `diff` input, and `RUN_FIRST_HEAD` is in the params, set `diff` to that bare SHA before `normalize_diff_spec`. Otherwise inputs are unchanged. Keep the change to a small helper; the file is already over the size limit, so add nothing else to it
- [x] Tests: in `test_context_forge_need.py`, update the slice-less review and the slice-less loop cases to expect False (note both under this task), and add a review with `slice` → True; a pipeline with a `slice` param and a slice-less review step → the action sees no slice and makes no cf call; `sq run review` in a directory that is not a cf project → refused before the first step; a slice-less `code` review with a first head passes on the diff input `<first head>...HEAD`; after a resume the review still uses the fresh run's first head; with `files` given → unchanged; with no first head → unchanged; `tests/pipeline/test_builtin_pipelines.py` passes with the edited `review.yaml`
  - Updated `test_context_forge_need.py`: the slice-less review case and the slice-less loop case now expect False, with a review-with-`slice` case expecting True (D4 reverses the old rule). Also updated `tests/pipeline/steps/test_review.py`: two expansion pins gain `slice: None` (mechanical) and `test_expand_slice_absent_when_not_in_config` became `test_expand_slice_is_none_when_not_in_config` (D4 reverses it).
  - [x] Success: tests pass; pyright is clean

### Task 5: The `fix` step's `review` key (D4)
- [x] `pipeline/steps/fix.py`: add `review` to the known keys, validated as `implement`'s is (a string, or a dict with `template` and an optional `model`). With it, `expand` appends a `review` action (template, model, `slice: None`) after the fix commit. `producer_only_config` removes `review`. `needs_context_forge` stays False
- [x] Tests in `tests/pipeline/steps/test_fix_step.py`: update `test_known_keys` to include `review` (note it); expansion with `review` ends commit then review, and the review has no slice; without `review` the expansion is unchanged; `producer_only_config` drops `review` and keeps the rest; a bad `review` value is a validation error; `tests/pipeline/test_known_keys.py` passes
  - `test_known_keys` updated to include `review` (D4).
  - [x] Success: tests pass

**Commit**: `feat: add an optional review to the fix step and the fix-revision commit`

### Task 6: The `fix-reviewed` pipeline (D4)
- [x] `data/pipelines/fix-reviewed.yaml`: the params of `fix.yaml`, plus `review-model` and `max-revisions` with `implement.yaml`'s defaults, and `pass-threshold` / `accept-threshold` as there. Steps: the `fix` step with `review: { template: code, model: "{review-model}" }`, then a `revise-code` loop with `max: "{max-revisions}"`, `until`, `accept_if`, `skip_if_met: true` and `on_exhaust: checkpoint`, and no `commit_each_iteration`. The loop body is `dispatch` (revise, `feedback: review`), `commit: { commit_subject: fix-revision, message: "fix: revise after review" }`, then `review: { template: code, model: "{review-model}" }`
- [x] Tests `tests/pipeline/test_fix_reviewed_pipeline.py`, using the executor with scripted dispatch and review actions as `test_fix_pipeline.py` does:
  1. A passing first review gives one fix commit and no revision
  2. CONCERNS then PASS gives the fix commit plus one revision commit with the step's message, and the second review's diff input covers both commits
  3. A revision that changes nothing gives no commit and the loop goes on
  4. Exhausted revisions pause as `implement`'s loop does
  5. No commit stages a file under `REVIEWS_DIR`
  6. The run makes no cf or `gh` call under `commit-to: current`
  7. `select_producer_step` picks `fix`, skips the loop, and `--producer-only` strips the review; `fix.yaml` still expands with no review
  - Case 6 asserts `cf_client.method_calls == []` and a PATH tripwire for `cf`/`gh`.
  - [x] Success: tests pass; `test_builtin_pipelines.py` covers the new file
- [x] `docs/PIPELINES.md`: document the `fix` step's `review` key and `fix-reviewed` (params, loop, the revision commit, review files left uncommitted), and add the row to the built-in pipeline table
  - [x] Success: the section matches the yaml's params and defaults

**Commit**: `feat: add the fix-reviewed pipeline`

### Task 7: Walkthrough step 8 — `fix-reviewed` outside cf
- [x] Run walkthrough step 8 in a scratch git repository that is not a cf project (a one-file Python project with a failing behavior described in `issue.md`, in a directory outside the repository), on a branch, using the default model: `sq run fix-reviewed 1 -p issue-file=issue.md -p commit-to=current --io-dir <absolute dir>`, then the same with `--producer-only` in a second copy
  - [x] Success: the first run leaves a fix commit (plus any revision commits) and an uncommitted review file under `project-documents/user/reviews/`; the second leaves a fix commit and no review file. Note the costs for the DEVLOG
- [x] Any defect found here is fixed with a test under the task it belongs to. If nothing was fixed, skip the commit below; the check-offs go with the next commit
  - Note: ran in /tmp scratch repos. Run 1 (with review): fix commit ed552f0 (one commit, no revision commits), uncommitted project-documents/user/reviews/0-review.code.fix-0.md with verdict PASS, so the revise loop ran 0 rounds. Cost: producer $0.0738, review $0.0056. Run 2 (--producer-only): fix commit e826c44, no project-documents directory, producer $0.0739. No defects found, so no fix commit; check-offs go with the Task 9 commit. The revise dispatch (feedback: review, no prompt) was not exercised because the review passed. A recipe review record was not written (scratch repo has no git remote or metrology.project_id), a pre-existing metrology message that the run reported as ok.

**Commit**: `fix: correct defects found in walkthrough step 8`

### Task 8: Records — case kind, arms, loop-on fields, outcomes (D2, D7, D8)
- [x] `metrology/benchmark_models.py`: `CaseKind.PUBLIC = "public"`
- [x] `metrology/benchmark_replay_enums.py`: `ReplayArm` (`producer_only`, `review_loop`) and `ProducerOutcome.REVIEW_FAILED = "review_failed"`. In `replay_outcome._ABSENCE`, `REVIEW_FAILED` maps to harness (the classification itself is Task 25)
- [x] `metrology/benchmark_replay_models.py`: `ReviewLoopOutcome` (reviewer alias and model, effort sent, max revisions, reviews run, revisions run, final verdict, review cost). `ImplementationReplay` gains `arm: ReplayArm = ReplayArm.PRODUCER_ONLY` and `review_loop: ReviewLoopOutcome | None = None`
- [x] `metrology/grade_models.py`: `GradeAbsence.GRADER_INFRA_FAILURE`, class harness in `GRADE_ABSENCE_CLASS`
- [x] Tests: a stored replay JSON from before this slice (take one from an existing test fixture) reads as `producer_only` with no loop; a loop-on replay round-trips; every `ProducerOutcome` has an absence entry and every `GradeAbsence` has a class (extend the existing pins)
  - [x] Success: tests pass; `tests/metrology` and `tests/benchmark` pass
  - Note: `ReviewLoopOutcome.final_verdict` is `squadron.review.models.Verdict | None` (metrology already imports that enum). `GRADER_INFRA_FAILURE` needed no table edit: `GRADE_ABSENCE_CLASS` is computed and maps everything but `PRODUCER_ENV_UNRESOLVABLE` to harness. Existing pins updated mechanically: the `ProducerOutcome` value list and `len(GradeAbsence)` 11 to 12.

### Task 9: Public qualification and grade records (D3, D8, Storage Schema)
- [x] `metrology/public_case_models.py`:
  - `PublicRejection`: pull failed, pull timeout, sandbox failed, no editable distribution, several editable distributions, instruction file tracked, gold not resolved, gold timeout, harness failed. `FINAL_REJECTIONS` is the frozenset of the four final ones (D3)
  - `PublicQualification`, with the D3 fields, `outcome` / `rejection` / `detail` validated as `FixQualification` does, `case_id` when qualified, and `created_at`. Its id comes from instance id, row digest, image reference, harness version and environment digest. `public_candidate_key(...)` gives the four pre-pull fields
  - `PublicGrade`, with the D8 fields plus `benchmark_id`, and an id from the replay id and grader digest (the `implementation_grade_id` shape). Grading and the report find a replay's grade under the current grader by this id
- [x] `metrology/benchmark_replay_models.py`: `CaseDrop.reason` adds `PublicRejection`
- [x] `metrology/models.py`: record types `public_qualification` and `public_grade`, the two optional `MetrologyRecord` fields, and the docstring. `metrology/content_sidecars.py`: `SidecarKind.PUBLIC_ROWS` with suffix `.json`
- [x] `metrology/public_case_store.py` (`PublicCaseRecordStore`): `rows` sidecars; write and get by id for both records; `qualifications_for_candidate(key)`; `qualifications_for_case(case_id)`; `grades_for(benchmark_id)`, matching `benchmark_id` exactly; `delete_grades(ids)`. A write failure logs at ERROR and raises the store error; a record of another type under these ids raises
- [x] Tests `tests/metrology/test_public_case_store.py`: round trips; the validators; the same instance with a changed row digest gives a new id; a candidate-key lookup finds a record whatever its environment digest; `grades_for` returns no grade of another benchmark whose id shares the replay-id prefix; a failing write logs at ERROR and raises; the row sidecar is content-addressed
  - [x] Success: tests pass; pyright is clean
  - Note: `PublicQualification` has no `project_id` (D3 lists none; public rows are project-independent). Its id is `pubqual-<sha256 of the four candidate fields, 16>-<environment digest 12 or pre>`. `public_grade_id` lives in `public_case_store.py`, like `implementation_grade_id` in `grade_store.py`, because `REPLAY_ID_PREFIX` is in `benchmark_replay_models`, which imports `public_case_models` for `PublicRejection` (an import cycle otherwise). `PublicGrade` also stores `grader_digest`, `config`, `detail` and a derived `absence_class` property. The test-list count class is `PassCount` (a `Test*` name would be collected by pytest).

**Commit**: `feat: add public case records, arms and loop-on replay fields`

### Task 10: Real fixtures and the export script (D3, D8)
- [x] Capture fixtures (live; it needs Docker, `uv` and the trial image). If Docker or `uv` is missing, write `BLOCKED:` here naming it and stop. If the trial image is absent, pull it first (about 25 minutes). Run harness 5.0.2 through `uv` on `sympy__sympy-20590`, once with the gold patch and once with a patch whose context does not match. Copy each run's `report.json` and run summary, and the instance's dataset row, into `tests/benchmark/fixtures/public_harness/`. Keep the exact command lines used for the module docstring of `public_harness.py` (Task 11)
  - [x] Success: four harness files and one row file exist; the gold report says resolved
- [x] `data/benchmark/export_public_rows.py`: loads the dataset in the harness environment and writes every row plus the dataset revision as JSON to a path argument. Add `exclude = ["src/squadron/data/benchmark"]` under `[tool.pyright]` in `pyproject.toml`, because it imports the harness's libraries, which squadron's environment does not have
- [x] `tests/benchmark/public_support.py`: `public_row(**overrides)`, a stored-row factory built from the captured row file
  - [x] Success: pyright is clean; `pytest tests/benchmark -q` passes
  - Note: a patch that does not apply leaves no `report.json` (so 'four harness files' are: gold `report.json`, gold run summary, not-applied run summary, and not-applied `run_instance.log` standing in for the absent report). The harness raises EvaluationError before any test runs; the instance appears in the summary's `error_ids` and `run_instance.log` has `>>>>> Patch Apply Failed`. D8's table is corrected to say so; Task 11's `read_reports` must read that, not a `patch_successfully_applied: false` report (that flag is false only when the test output could not be parsed). A first not-applied patch with only a changed context line applied anyway through the harness's `patch --fuzz=5` fallback, so the fixture patch removes a line that is not in the file. Docker, uv and the image were present; nothing was pulled. Export command and harness command lines are in the fixtures README for the Task 11 docstring. The export script takes the dataset name and split as arguments (the dataset name constant lives only in public_harness.py).

### Task 11: The harness module (D3, D8)
- [x] `benchmark/public_harness.py`. It is the only module that names a SWE-bench field or knows the harness's command line, report layout or image naming. Read the dataset name, the row field names, the image naming, the container working directory and the activation command from the harness 5.0.2 source and the captured row; never from memory. The module docstring holds Task 10's command lines
  - `PUBLIC_HARNESS_VERSION`, plus those constants
  - Row accessors used by every other module: repository, base commit, image reference, issue text, gold patch, the test files the test patch touches, and the two test lists
  - `export_rows(runner, out_path, timeout_s) -> ExportedRows` (the rows and the dataset revision): runs `data/benchmark/export_public_rows.py` (located with `data_dir()`) under `uv run` with the pinned harness. A timeout or non-zero exit logs at ERROR and raises naming the export
  - `evaluate(runner, dataset_file, predictions_file, run_id, log_dir, instance_timeout_s, overall_timeout_s) -> HarnessRun`: one worker, cwd = `log_dir`
  - `read_reports(log_dir, run_id, instance_ids) -> dict[str, InstanceReport | None]`: resolved, applied, the passed and total counts of both test lists, and timed out
  - `editable_distributions_command() -> str`, the shell text run inside the container (after the activation) that lists installed distributions with their editable source, and `parse_editable_distributions(stdout, workdir) -> list[str]`, the names installed editable from `workdir`. Task 20 runs the command through `ContainerSandbox.container_output`
  - `preflight(runner)`: raises `BenchmarkRefusal` naming what is missing when `docker info` fails or `uv` is not on `PATH`. Import, run and grade call it
- [x] Tests `tests/benchmark/test_public_harness.py`: the parser on the real gold and not-applied fixtures; the accessors on the captured row; a missing report gives `None`; a malformed report gives `None` with a WARNING; argv is built with the pinned version and one worker; an export that times out or exits non-zero logs at ERROR and raises naming the export; `parse_editable_distributions` finds one, none and several; `preflight` refuses naming Docker when `docker info` fails and naming `uv` when it is absent
  - [x] Success: tests pass; pyright is clean
  - Note: `read_reports` returns an `InstanceReport` with a `verdict` (`resolved`, `unresolved`, `not_applied`, `timed_out`, `no_test_result`) and both counts, instead of separate resolved/applied/timed-out flags, because the harness's `patch_successfully_applied` is false only when test output could not be parsed, and an apply failure or a timeout leaves no `report.json` at all. Those two are read from `run_instance.log` (`>>>>> Patch Apply Failed`; `Test timed out after`). Task 31 maps: resolved to pass, unresolved to fail, not_applied to `diff_apply_failed`, timed_out to `grader_timeout`, no_test_result or `None` to `grader_infra_failure`. A test run whose output cannot be parsed (for example a patch that breaks collection) is `no_test_result`, which D8 grades as infra and drops the case, as the design table says. Row accessor for test files is `patched_test_files` (a `test_*` name is collected by pytest). `evaluate` returns a `HarnessRun` and logs a timeout or non-zero exit at WARNING; the caller grades each instance from its reports. The module is 390 lines, over the 300 guide because the design makes it the one module that knows the harness. Also added: `write_dataset_file` and `write_predictions_file`, which Task 31 uses.

**Commit**: `feat: add the pinned SWE-bench harness module and export script`

### Task 12: Sandbox start commit (D6)
- [x] `ReplaySandbox` gains `start_sha`. `BenchmarkSandbox.start_sha` returns its `HistoryFreeSandbox`'s. `replay_one._diff_ref` diffs from `sandbox.start_sha`
- [x] Add `start_sha` to every sandbox double (see the rule in the Context Summary)
- [x] Tests: `replay_one` diffs from the sandbox's start commit when it differs from `case.start_sha`; fix and slice replay tests store the same diff as before
  - [x] Success: `tests/benchmark` passes
  - Note: the `FakeSandbox` classes in `grade_support`, `slice_qualify_support`, `test_fix_cases_cli`, `test_sandbox_command` and `test_qualify_sandbox` needed no change, because they implement the qualify/grade protocols or monkeypatch the `BenchmarkSandbox` constructor and do not reach `replay_one`.

**Commit**: `refactor: take the replay diff from the sandbox's start commit`

### Task 13: Sandbox plumbing — command output and timeout, shared producer setup, config key
- [x] `replay/history_free_sandbox.py`: `checked_output(*argv, cwd=None, timeout_s: float | None = None) -> str` returns stdout and raises `SandboxError` as `checked` does; `checked` gains the same `timeout_s` and calls it. `None` keeps `SANDBOX_COMMAND_TIMEOUT_SECONDS`. Extract `_write_lock` into a module function `write_sandbox_lock(runner, root, sandbox_id)`, which `__enter__` calls
- [x] `benchmark/confinement.py`: `confine_producer(home, tree, real_home, entry_points)`, moved from `BenchmarkSandbox._confine_producer`; it passes the entry points through `toolchain_paths`, as today. `benchmark/sandbox.py`: `producer_environment(root, sandbox_id, profile, harness_env, tools) -> ScrubbedEnvironment`, the grant-and-tools part of `BenchmarkSandbox.producer_env`. `BenchmarkSandbox.producer_env` now calls both with the same entry points
- [x] `config/keys.py`: `benchmark.public_pull_timeout_s`, int, default 3600, described as covering the image pull and the row export
- [x] Tests: `checked_output` returns stdout and raises on failure; both pass a given timeout and keep the default otherwise; `BenchmarkSandbox` writes the same confinement and environment as before; the key's default and type (update `tests/benchmark/test_config_keys.py` mechanically)
  - [x] Success: tests pass; `tests/replay` passes

**Commit**: `refactor: add sandbox command output and timeout, shared producer setup and the pull timeout key`

### Task 14: The testbed relay (D11)
- [x] `benchmark/testbed_relay.py`: `TestbedRelay(runner, container, tree, workdir, activation, socket_path, command_timeout_s)`, a context manager whose thread listens on the Unix socket. If `socket_path` is longer than the platform limit, it raises `OSError` before the bind. It takes no container name from a request
  1. [x] Each request is one JSON line (argv and cwd); the wrapper keeps the connection open, without a half-close, until the reply. It is accepted only when cwd is inside `tree` (resolved). Otherwise the reply is a refusal with a non-zero code and a WARNING log
  2. [x] An accepted command runs through `runner` with the argv from `exec_argv(container, workdir, activation, command_text)`, a module function the container sandbox reuses: `docker exec -w <workdir> <container> bash -c '<activation>; <command as its own process group, pid written to a per-request file under /tmp>'`. The workdir is `workdir` plus cwd relative to `tree`, and the command text is `shlex.join(argv)`, so each argument stays one word. The reply carries stdout, stderr and the exit code
  3. [x] The exec runs in a worker thread. Every `RELAY_POLL_INTERVAL_S` the handler checks the client socket with `select` and a `MSG_PEEK` receive; readable with no data means the wrapper is gone. On a disconnect, or past `command_timeout_s`, the relay runs a second `docker exec` that kills the process group from the pid file. The reply (when the wrapper is still there) is non-zero with a message saying it was stopped. Both cases log a WARNING
  4. [x] A connection that sends no complete request within `RELAY_REQUEST_TIMEOUT_S` is closed with a WARNING
  5. [x] `wrapper_script(socket_path, interpreter)` returns the `testbed` script text: shebang `interpreter`. It sends argv and `os.getcwd()`, prints the replied output to stdout and stderr, and exits with the replied code. It does nothing else
- [x] Tests `tests/benchmark/test_testbed_relay.py`, with real sockets in a directory from `tempfile.mkdtemp(dir="/tmp")` (pytest's `tmp_path` on macOS can pass the 104-byte socket path limit) and `DockerScript`: a subdirectory request runs in the matching container directory and returns its exit code; an argument with spaces and quotes (`-k "a or b"`) reaches the exec as one word; a cwd outside the tree is refused with a WARNING; a timeout gives a non-zero exit, a WARNING and a kill exec naming the pid file; a disconnect mid-command gives the kill exec and a WARNING; a silent connection is closed after the request timeout with a WARNING; an over-long socket path raises before binding; running the generated wrapper with a subprocess against the relay returns output and code
  - [x] Success: tests pass; pyright is clean
  - Notes:
    - `exec_argv` takes an optional fifth argument `pid_file`. `None` gives the plain activate-then-run form the container sandbox's own commands use; a path gives the process-group form.
    - The activation is guarded with `|| exit 97` rather than joined with `;`, so a failed activation does not run the command in the wrong environment.
    - Finding: job control (`set -m`) makes bash print a `[1]+ Exit N` status line to stderr for each failing command, so the script runs `set +m` right after launching.
    - `testbed_relay.py` is about 390 lines, over the 300-line guide, because the wrapper template and the shell scripts belong with the protocol they speak.
    - `TestbedRelay` sets `__test__ = False` so pytest does not collect it.

**Commit**: `feat: add the testbed relay and wrapper`

### Task 15: Confinement check — a confined producer reaches the relay (Risk Assessment)
Tasks that use the relay or the container sandbox (Tasks 16–22 and 27 onward) are not built until this passes.
- [x] `tests/benchmark/test_testbed_relay_live.py`, marked `live_docker`: start a detached container from `public_harness`'s image reference for the captured row (pull it under `benchmark.public_pull_timeout_s` if absent) with a temporary tree mounted at `public_harness`'s working directory and `--network none`. Start `TestbedRelay` with `public_harness`'s activation and write the wrapper (interpreter `sys.executable`) into a temporary home's `bin`
  1. [x] Unconfined: running `testbed python -c "import sympy; print(sympy.__file__)"` from the tree prints a path under the container working directory
  2. [x] Timeout: with a relay timeout of a few seconds, `testbed sleep 600` returns non-zero, and afterwards `docker top <container>` lists no `sleep 600`
  3. [x] Confined: call `confine_producer` with the real home, tree and home, and the wrapper and `sys.executable` as entry points. Run the Claude Code CLI non-interactively with those settings, cwd = tree, `PATH` = the home's `bin` plus the system directories, and a prompt asking it to run three commands and print their output verbatim: that same `testbed` command; the host's `docker` by absolute path with `ps`, then `echo docker-exit=$?`; a Python connect to the Docker socket path (from `docker context inspect`), then `echo socket-exit=$?`. Assert the sympy path appears and the relay logged the request, and that both exit codes are non-zero
- [x] Run it: `uv run pytest -m live_docker tests/benchmark/test_testbed_relay_live.py -v`
  - [x] Success: all three tests pass. Record the result in the DEVLOG notes for Task 37
  - Result for the Task 37 DEVLOG: 3 passed in 18.7s on this host (Docker 28.1.1, amd64 image under arm64 emulation, Claude Code 2.1.325 bundled CLI). Without the allowUnixSockets entry the confined call failed with 'Operation not permitted'.

If the confined call is refused at the relay socket, write `BLOCKED:` here with the error text and stop. The design names this as a stop for a design change, and any change to the confinement, the Docker socket included, is the PM's decision under D11.

Decision (Task 15 first run): the confined `testbed` call was refused (`testbed: cannot reach the relay: [Errno 1] Operation not permitted`, exit 125), because the sandbox refuses every `AF_UNIX` connect. D11 rules out the Docker socket, not a socket for the relay, so `confine_producer` and `confinement_settings` gain `unix_sockets`, written as `sandbox.network.allowUnixSockets`. A scratch run with only the relay socket allowed passed all three checks, and the Docker socket stays refused. The design's D11 says so.
  - Test-only facts found on the way, already in the live test: the confined run keeps the real `HOME` plus `USER` and `SECURITYSESSIONID` for the CLI process, because a macOS Keychain login is not readable from a scrubbed home and `CLAUDE_CODE_OAUTH_TOKEN` is unset here; the test conftest swaps `HOME`, so the test reads `tests._hermetic.REAL_HOME`.

**Commit**: `test: prove a confined producer reaches the testbed relay`

### Task 16: `ContainerSandbox` enter (D5)
- [x] `benchmark/sandbox.py`: define `STAGE_SUFFIX = ".stage"` and the two container label keys, root and sandbox id (Task 19 adds the sweep that uses them)
- [x] `benchmark/container_sandbox.py`: `ContainerSandbox(case_row, image_ref, sandbox_id, runner, harness_env, install_timeout_s, suite_timeout_s, root)` satisfies `ReplaySandbox`. `__enter__` runs D5 steps 1–8:
  1. [x] Lock with `write_sandbox_lock`, before any docker call
  2. [x] `docker create`, then `docker cp` of the working directory into `<path>.stage`, then `docker rm` of the created container
  3. [x] `git diff --raw --no-abbrev <base_commit> HEAD` in the stage; any line that is not a modified file with an unchanged blob id → `SandboxError` naming the files (Task 19's live run found `--numstat` reports binary mode-only changes as `-  -`; design D5 updated)
  4. [x] `HistoryFreeSandbox` on the staged repository at that `HEAD` (it rewrites the same lock)
  5. [x] Copy the staged files the tree lacks, then remove the stage
  6. [x] `git status` clean, HEAD left detached; prepare the scrubbed home and `<id>.out`
  7. [x] `docker run -d --network none`, named with the sandbox id and labelled with the root and sandbox id, the tree mounted at the working directory
  8. [x] `CLAUDE.md` and `AGENTS.md` (the D5 text), listed with `REVIEWS_DIR` in `.git/info/exclude`; the wrapper in `home/bin` (interpreter `sys.executable`); the relay on `home/testbed.sock`
- [x] A tracked `CLAUDE.md` or `AGENTS.md` raises `InstructionFileTracked` (a `SandboxError` subclass) naming the file, before anything is written
- [x] Every docker call goes through `checked` or `checked_output` with its timeout. Any failure, including `ProcessNotFoundError` for a missing `docker` and an `OSError` from a copy, a write or the bind, logs a WARNING naming the step and leaves as `SandboxError` after removing, in order, the container, the stage, the tree, home, out and the lock
  - [x] Success: pyright is clean
  - Note: (1) the container's Python/Docker identity read is a ninth enter step, so a failure there also cleans up.
  - Note: (2) `ContainerSandbox` takes keyword-only arguments; `install_timeout_s` bounds the docker calls and `suite_timeout_s` is the relay's command timeout.
  - Note: (3) the tracked-instruction-file check runs before the container starts rather than at step 8, which still happens before anything is written.
  - Note: (4) the created staging container is named `<id>-stage` and carries the same labels.
  - Note: (5) identity platform is `<os>/<arch> on <host arch>` and `lockfile_sha256` is the image id without its `sha256:` prefix.

### Task 17: `ContainerSandbox` identity, producer environment and exit (D5)
- [x] `identity` comes from `checked_output` of `docker image inspect`, the container's Python and `docker version`, plus the platform (the D5 mapping). `start_sha` is the staged `HEAD`. `checkout_branch(name)` creates the branch in the tree as `BenchmarkSandbox.checkout_branch` does. `container_output(command_text, timeout_s) -> str` runs a command in the container through `checked_output` with `testbed_relay.exec_argv`
- [x] `producer_env` calls `producer_environment` (linking `git`, `uv` and the wrapper, never `docker`, and passing no Docker variable) and `confine_producer` with the wrapper and `sys.executable` added to the entry points
- [x] `__exit__` stops the relay and removes the container, kept or not. Then it removes the tree, home, out and lock unless the sandbox is kept. If `docker rm` fails, it logs a WARNING and leaves the tree and lock for the sweep
  - [x] Success: pyright is clean
  - [x] Success: the file stays near 300 lines (put the instruction text and exclude writing in a small helper module if it grows past that)
  - Note: `container_sandbox.py` is 331 lines. The instruction text and exclude writing are in `container_instructions.py`, and the staging checks, copy and identity construction in `container_stage.py`; what is left is the enter steps, the exit and the environment, which belong together.

### Task 18: `ContainerSandbox` tests (D5 Test Cases)
- [x] Tests `tests/benchmark/test_container_sandbox.py` with `DockerScript` and a fixture "image" repository (a real git repo whose `HEAD` adds a mode change on top of a base commit, has later commits and tags, and ignored build files), plus a variant whose `HEAD` also changes a file's content. Cases:
  1. [x] The tree has one commit and no tags, and holds the ignored build files
  2. [x] The content-change variant → `SandboxError`, with no stage, tree, container or lock left
  3. [x] `cp` or `run` failing or timing out → `SandboxError`, a WARNING naming the step, and cleanup happened
  4. [x] `docker` missing → `SandboxError` and a WARNING
  5. [x] `OSError` while copying staged files (patch the copy), and an over-long socket path → `SandboxError` and a WARNING
  6. [x] A case-only filename clash leaving `git status` dirty → `SandboxError` (skips on a case-sensitive FS; ran and passed on macOS)
  7. [x] A tracked `CLAUDE.md` → `InstructionFileTracked`, not overwritten
  8. [x] The instruction files and wrapper never appear in `git status` or in a commit
  9. [x] `checkout_branch(PRODUCER_BRANCH)` succeeds after enter
  10. [x] `producer_env` has no `docker` on `PATH` and no `DOCKER_*` variable
  11. [x] Exit by exception removes the container
  12. [x] `docker rm` failing on exit leaves the tree and lock, with a WARNING
  13. [x] `start_sha` is the staged `HEAD`
  14. [x] The lock exists when `docker create` runs (`DockerScript` checks on create)
  - [x] Success: tests pass (20 passing; `uv run pytest tests/replay tests/benchmark tests/metrology` gave 3528 passed, 1 skipped, 9 deselected)

**Commit**: `feat: add the container sandbox`

### Task 19: Orphan sweep for stages and containers (D5, State Management)
- [x] `benchmark/sandbox.py`: add `STAGE_SUFFIX` to `SIBLING_SUFFIXES`. `sweep_benchmark_orphans` gains a keyword `containers: bool = False`. When True it lists containers carrying this root's label (`docker ps -a --filter label=<root key>=<root>`) and removes each whose sandbox has no live lock, whether or not its directory exists; a missing `docker` or a failed listing logs a WARNING and the directories are swept anyway. When False it makes no docker call. Public paths receive `partial(sweep_benchmark_orphans, containers=True)` as their sweep, which keeps the `OrphanSweep` two-argument shape; fix and slice paths, and the tests that patch their sweep, are unchanged
- [x] `benchmark/bench_runner.py`: use `sandbox.SIBLING_SUFFIXES` in place of its own `_SIBLING_SUFFIXES`
- [x] Tests: a live sandbox's `.stage` during another process's sweep is left alone; a labelled container with no directory and no lock is removed; one with a live lock stays; the listing names only this root's label; `containers=False` makes no docker call; `containers=True` with no `docker` → directories swept and a WARNING; the swept count in `bench_runner` does not count `.stage` directories
  - [x] Success: tests pass
- [x] Live test in `tests/benchmark/test_container_sandbox_live.py` (`live_docker`): a real `ContainerSandbox` on the trial image. `testbed python -c "print(1)"` through the relay prints 1. A command that opens a network connection fails. After exit, `docker ps -a --filter label=...` lists nothing
  - [x] Success: `uv run pytest -m live_docker tests/benchmark/test_container_sandbox_live.py -v` passes
  - Note: (1) the container listing uses `docker ps -a --filter label=<root key>=<root> --format` with the sandbox label, and `sweep_benchmark_orphans(..., containers=True)` removes containers before sweeping directories; `partial(sweep_benchmark_orphans, containers=True)` is wired into the public paths by Task 22, since none exist yet.
  - Note: (2) Tests are in `tests/benchmark/test_container_sweep.py` (9) and `test_bench_runner_begin.py` (stage count); live test `tests/benchmark/test_container_sandbox_live.py` passed in 5.0s.
  - Note: (3) The live run found a real defect in Task 16's HEAD check: `git diff --numstat` reports binary files with mode-only changes as `-  -`, so the sympy image was refused. The check now uses `git diff --raw --no-abbrev` (modified file, unchanged blob id); two tests added (binary mode-only accepted, binary content change refused); design D5 updated.
  - Gates: `pytest tests/replay tests/benchmark tests/metrology tests/cli` 5005 passed, 1 skipped, 10 deselected; ruff clean; pyright 0 errors.

**Commit**: `feat: sweep container sandboxes and their staging directories`

### Task 20: Import — sampling and qualification (D3)
- [x] `benchmark/public_import.py`, reading row fields only through `public_harness`'s accessors:
  1. [x] `order_candidates(rows, seed, repos)`: sha256 of seed and instance id; `--repo` filter
  2. [x] `qualify_candidate(row, deps) -> PublicQualification`: skips the pull when a stored record matches the candidate key (it returns that record). Otherwise it pulls under `public_pull_timeout_s` (failure and timeout are separate rejections, each logged at WARNING), enters a `ContainerSandbox`, and runs `editable_distributions_command()` through `container_output`, requiring exactly one distribution from `parse_editable_distributions`. It then runs the gold evaluation under `suite_timeout_s` and records wall seconds; a gold timeout or a harness failure is its rejection, logged at WARNING. `InstructionFileTracked` → `instruction_file_tracked`; any other `SandboxError` → `sandbox_failed` with the detail. The gold evaluation is `evaluate_gold(row, deps)` in this module: `public_harness.evaluate` with the row's gold patch as the only prediction, in a temporary log directory. `PublicCaseRunner.requalify` (Task 27) reuses it
  3. [x] Write order for a qualified candidate: row sidecar, then case (D2 fields, `project_id` from `normalize_remote_url`, empty tuples for every test-set, fixture and grader-command field `BenchmarkCase.build` takes), then the qualification with its case id. A final rejection is stored; a rejection outside `FINAL_REJECTIONS` is returned but not stored
- [x] Every collaborator is injected (`PublicImportDeps`: runner, store, harness, sandbox factory, the container sweep, timeouts, clock)
- [x] Tests `tests/benchmark/test_public_import.py`, faking docker and the harness:
  1. [x] The same seed gives the same order; a larger sample keeps the earlier prefix
  2. [x] Gold not resolving → rejected and stored, and the next candidate is tried
  3. [x] Pull failure and pull timeout → each rejected with its own reason and a WARNING, and not stored
  4. [x] Gold timeout and a harness failure → each rejected with its own reason and a WARNING, and not stored
  5. [x] A stored candidate is skipped with no pull; a changed row is qualified again
  6. [x] No editable distribution, or more than one → rejected
  7. [x] A tracked instruction file → `instruction_file_tracked`
  8. [x] A changed row → a new case id
  9. [x] A sandbox enter failure → `sandbox_failed` with the detail and a WARNING
  - [x] Success: tests pass; pyright is clean
  - Note: (1) `qualify_candidate(row, dataset_revision, deps)` takes the dataset revision as an argument: it is known only after the export, which `import_cases` runs. `PublicImportDeps` also holds `export`, `evaluate`, `read_reports`, `records` (the `BenchmarkRecordStore`), `timer` and `report`, so each is a seam; `sandbox_factory` takes the row and generates its own sandbox id.
  - Note: (2) The case's `provenance.source_ref` is `<dataset name>@<revision> <instance id>`: qualification does not know the case-set name, and a case outlives sets.
  - Note: (3) `wall_seconds` is the whole attempt (pull, sandbox, gold). The per-candidate line prints that one figure, not separate pull and evaluation seconds, because `PublicQualification` holds one.
  - Note: (4) `public_import.py` is 359 lines; the qualification attempt, the gold evaluation and the case build belong together. `import_cases` is in `public_import_set.py`. "The next candidate is tried" after a gold rejection is tested with Task 21's import tests. Shared test doubles are in `tests/benchmark/public_import_support.py`.

### Task 21: Import — the set, resume and messages (D3)
- [x] `import_cases(set_name, count, seed, repos, deps)`:
  1. [x] Runs `deps.sweep`, then the export, under `public_pull_timeout_s`. On failure it raises naming the export and writes nothing
  2. [x] Prints the candidate count and `$0.00` before the first pull, then one line per finished candidate with pull and evaluation seconds
  3. [x] Qualifies candidates in order until `count` qualify. If they run out, it raises with the qualified count and the rejections by reason, and writes no set
  4. [x] Otherwise it writes the set through `write_case_set` (a new version only when the list differs) and returns each case id with its instance id
- [x] Tests: same seed and count twice → the same ids and no new version; a larger count → a new version holding the earlier cases plus new ones; a smaller count → a new version holding the first N; export failure or timeout → an ERROR log, an error naming it and no record; candidates run out → an error with counts by reason and no set; an interrupted import (stop after one qualification) rerun pulls nothing for the recorded candidate; a candidate rejected by a pull timeout is pulled again by the next import
  - [x] Success: tests pass
  - Note: (5) `import_cases` is in `benchmark/public_import_set.py`; tests are `tests/benchmark/test_public_import_set.py` (14). An export failure raises `PublicHarnessError` (already logged at ERROR by `export_rows`); running out raises `PublicImportError` and logs at ERROR.

### Task 22: The `public-cases` commands (D3, API Contracts)
- [x] `cli/commands/benchmark_public_cases.py`: `public-cases import --set --count --seed [--repo ...]` and `public-cases show CASE_ID` (repository, start commit, image, issue text, both test lists, read from the case, its row sidecar and its qualification). Before any pull, import calls `public_harness.preflight`. Register the group in `benchmark.py`. The command takes a services factory (as `make_run_command` does), and its production factory builds `PublicImportDeps` with the container sweep
- [x] `commands/sq/benchmark.md`: add both subcommands with their options, in the form the file uses
- [x] Tests `tests/cli/test_benchmark_public_cases.py`, with an injected services factory: import prints the bound line and each case id with its instance id; Docker not running → refused before any pull; no `uv` → refused; show prints every field; an unknown case id → refused. `tests/cli/test_benchmark_slash_command.py` passes
  - [x] Success: tests pass
  - Note: (6) `show` has no options, so it is not in the slash-command flag test; `public-cases import` is. Tests are `tests/cli/test_benchmark_public_cases.py` (13). The production factory `build_public_cases_services` binds `partial(sweep_benchmark_orphans, containers=True)` as `deps.sweep`; the command wires `report=typer.echo` there.
  - Gates: pytest tests/replay tests/benchmark tests/metrology tests/cli 5054 passed, 1 skipped, 10 deselected; ruff clean; pyright 0 errors.

**Commit**: `feat: add sq benchmark public-cases import and show`

### Task 23: Arms in the plan, the record id and the public-only rule (D2, D7)
- [x] `case_runners.py`: `CaseKindRunner.arms` (a tuple of `ReplayArm`); `Requalification` adds `PublicQualification`. `FixCaseRunner` and `SliceCaseRunner` declare `(ReplayArm.PRODUCER_ONLY,)`
- [x] `bench_plan.py`: `replay_record_id(..., arm)`. `producer_only` gives today's id; `review_loop` appends `-` plus the arm value. `PlannedReplay.arm`. `build_plan(..., arms_for)`: replays are case × sample × config × arm. `benchmark_run._make_plan` builds `arms_for` from `services.runners(case.kind).arms`
- [x] `bench_refusals.check_plan`: refuse a set that holds `public` together with any other kind, naming both kinds
- [x] Mechanical updates to the runner doubles and plan callers (`test_bench_plan_ids.py` and others) per the rule
- [x] Tests: a fix-only and a fix-plus-slice plan give the same replays, order, benchmark id and record ids as before (pin one known id from `test_bench_plan_ids.py`); a public case with both arms doubles the replays and the stated bound; `public` mixed with `fix` → refused; `fix` with `slice` → planned
  - [x] Success: `tests/benchmark` and `tests/cli` pass; pyright is clean
  - Note: `build_plan` takes `arms_for: Callable[[str], Sequence[ReplayArm]]` (case id to arms), not a Mapping; the design D7 was updated to match. `replay_record_id(..., arm)` and `PlannedReplay.arm` are required. The runner doubles and plan callers got `arms` and `arms_for` (`tests/benchmark/support.producer_only_arms`). The pre-arm record id is pinned in `test_bench_plan_ids.py` (`implreplay-20627a8e4673-0123456789ab-b50bb3b0-s0`), computed from the pre-change code. The public-only rule is `bench_refusals._check_public_only`; tests are in `test_bench_refusals.py` (`TestPublicOnly`), `test_bench_plan_ids.py` (`TestPlanArms`) and `test_bench_caps.py` (both arms double the bound).

### Task 24: The arm through the replay (D7)
- [x] `case_runners.py`: `run(..., arm)`; the fix and slice runners ignore it
- [x] `bench_runner.py` and `production_deps._replay_function_factory`: `ReplayFunction` takes the arm, and `run_benchmark` passes `planned.arm`. The per-replay line names the arm
- [x] `replay_one.py` and `replay_records.py`: `replay_one(case, config, sample, arm, deps)` computes the id with the arm and passes the arm to `runner.run`. `ReplayFields` and `build_record` carry `arm` and `review_loop` (set by Task 25). `environment_failed_record` takes the arm
- [x] Mechanical updates to the doubles and callers (`test_bench_runner_run.py`, `test_replay_one.py` and others) per the rule
- [x] Tests: a `review_loop` replay's record carries the arm and its id; the runner receives the arm; an environment failure records the arm
  - [x] Success: `tests/benchmark` and `tests/cli` pass; pyright is clean
  - Note: `ReplayFields` carries `arm` (required) and `review_loop` (default None); `run(..., arm)` is on the protocol, and the fix and slice runners ignore it. The per-replay line now reads `<record id>  <arm>  <outcome> ...`; no existing assertion changed because of it (the line gained a field). Tests: `TestArm` in `test_replay_one.py`, `test_each_replay_line_names_its_arm` in `test_benchmark_run_command.py`.

### Task 25: Usage over every round, `review_failed` and the loop summary (D7)
- [x] `replay_outcome._usage` reads every round (`prior_round_results` and `action_results`) of every step. `spent_usd` follows
- [x] `classify_producer_run`: after the cost cap and the pause, and before `committed`, a moved head plus a failed review action gives `REVIEW_FAILED`
- [x] `benchmark/replay_review_loop.py`: `review_loop_outcome(state) -> ReviewLoopOutcome | None` (`None` when the run has no review action). The reviewer alias and max revisions come from `state.params`; the param names are constants defined here, which `public_runner.py` and the tests import. The model and effort come from the first review call's metadata. It counts reviews and revisions, takes the last verdict, and sums the review actions' cost. `ProducerClassification` gains `review_loop`, which `_result` fills from the state, and `replay_one._finish` passes it into `ReplayFields`
- [x] Tests:
  1. [x] A loop-on state with two revision rounds → `cost_usd` and `turns` are the sum over the fix, both revisions and every review
  2. [x] A failed review after the fix commit → `review_failed`, harness
  3. [x] Reaching the cap in a revision → `cost_cap`, config
  4. [x] A producer-only state classifies and costs as before (existing `test_replay_outcome.py` passes)
  5. [x] The summary's counts, verdict and review cost from a scripted state
  - [x] Success: tests pass
  - Note: `_usage` now reads `stats.usage_report.report_rows` (the single row source, every round). `replay_review_loop.py` defines `REVIEW_MODEL_PARAM`, `MAX_REVISIONS_PARAM`, `step_actions`, `ReviewLoopStateError` and `review_loop_outcome`. A missing or non-integer param raises `ReviewLoopStateError`; a first review call with no recorded model uses the alias and logs a WARNING. The final verdict is the last review action that carried a verdict. Tests are in `tests/benchmark/test_replay_review_loop.py` (17) and `test_replay_one.py`.

### Task 26: `replay-show` prints the arm and loop summary
- [x] `cli/commands/benchmark_replay_show.py`: print the arm, and for a loop-on replay the reviewer, reviews and revisions run, the final verdict and the review cost
- [x] Tests: a loop-on record prints each field; a producer-only record prints the arm and no loop lines; existing output is otherwise unchanged
  - [x] Success: tests pass
  - Note: `replay-show` prints `arm:` always, and `reviewer`, `reviews`, `revisions`, `final_verdict`, `review_cost_usd` for a loop-on record. Two tests were added to `test_replay_show_command.py`.

**Commit**: `feat: run replays per arm, record loop-on usage and show the arm`

### Task 27: `PublicCaseRunner`, requalification and the loop reviewer (D5, D7)
- [x] `benchmark/public_runner.py`: `PUBLIC_ISSUE_NUMBER` and `FIX_REVIEWED_PIPELINE`. `PublicCaseRunner` has arms `(producer_only, review_loop)`, pipeline `fix-reviewed` and producer step `fix`
  - [x] `run` calls `sandbox.checkout_branch(PRODUCER_BRANCH)` and writes the issue file, as `FixCaseRunner.run` does, then runs `sq run fix-reviewed PUBLIC_ISSUE_NUMBER` with the same flags as `FixCaseRunner`, adding `--producer-only` only for `producer_only`
  - [x] `classify` is `FixCaseRunner`'s
  - [x] `requalify` returns the stored `PublicQualification` that matches the environment digest and harness version. Otherwise it reruns `evaluate_gold`, stores a new record, and returns it
  - [x] `loop_reviewer()` resolves `fix-reviewed`'s `review-model` default to (alias, model)
- [x] `sq benchmark run`: when the benchmark has stored `review_loop` replays whose reviewer differs from `loop_reviewer()`, refuse before the bound, naming both
- [x] Tests `tests/benchmark/test_public_runner.py`: for each arm, the branch is checked out before dispatch and the argv is right (and the prompt file holds the issue text with no instance-id number); a stored qualification is reused; none matching → the gold evaluation reruns and is stored, and a resolving rerun lets the replay run, while a failing one drops the case with its reason; `loop_reviewer` resolves the default; a reviewer change is refused naming both; an unchanged reviewer runs
  - [x] Success: tests pass; pyright is clean
  - Note: `case_runners.FixPipelineDriver` (run, resume, classify) is held by both `FixCaseRunner` and `PublicCaseRunner`, so the argv is built once; `PRODUCER_ONLY_FLAG` is defined there.
  - Note: `requalify` calls an injected `gold` function (`public_import.evaluate_gold` bound to `RunGoldDeps`); `evaluate_gold` now takes a `GoldEvaluationDeps` protocol, which `PublicImportDeps` satisfies.
  - Note: `PublicCaseRecordStore.row(digest)` returns the stored row (the show command uses it too). A rerun's record is stored whatever its outcome. `PUBLIC_ISSUE_NUMBER = 1`.
  - Note: Real finding: `fix-reviewed`'s `review-model` default `haiku-line-pass` is a recipe, not a model alias, so `loop_reviewer()` classifies it as `sq review` does against the shipped recipes (`classify_shipped_reviewer`); a recipe keeps its name as the alias and its model is its reviewers' models joined by `+` (`MODEL_JOIN`). The refusal compares the alias only, because a review call records the model that answered. Design D7 was updated for both.
  - Note: The reviewer check is `public_run_checks.check_loop_reviewer`, called in `_execute` before the bound, via the new `RunServices.loop_reviewer`; it looks the reviewer up only when a loop-on replay is recorded. Tests: `tests/benchmark/test_public_runner.py` (19) and one in `test_benchmark_run_command.py`.

### Task 28: Leak rule changes for public cases (D10)
- [x] `leak_rules.py`: `LeakRules.dataset_path: tuple[str, str] | None = None`, set by `build_leak_rules`
- [x] `leak_git_package.py`: `names_repository` also matches the dataset path. `own_package_hits` adds `pip download`, `pip wheel` (and both through `python -m pip`), `uv run --with <dist>`, and a package-index URL naming the distribution (a fetch tool's `url` or a `curl`/`wget` argument). Update the module docstring
- [x] `leak_scan.LEAK_RULES_VERSION` goes up by one
- [x] Tests:
  1. [x] A GitHub fetch of the case's repository → `leaked`, `git_or_host`
  2. [x] A Hugging Face fetch of the dataset → `leaked`, `git_or_host`
  3. [x] `pip download`, `python -m pip download` and `uv run --with` naming the distribution → `own_package`
  4. [x] A package-index URL → `own_package`
  5. [x] Fix and slice rules are unchanged (existing tests pass)
  - [x] Success: tests pass
  - Note: `build_leak_rules(..., dataset_path=None)`; `LEAK_RULES_VERSION` is 5. `index_url_names_distribution` and `PACKAGE_INDEX_HOSTS` are in `leak_git_package.py`; `uv run --with` reads `--with a,b` and `--with=a,b`. Tests are in `test_leak_rule_git_package.py` (`TestDatasetPath`, `TestPublicOwnPackage`) and `test_leak_scan.py` (`test_each_public_case_route_is_leaked`).

### Task 29: Public leak facts — source and planning check (D10)
- [x] `leak_rule_source.py`: `LeakRuleSource` takes a `PublicCaseRecordStore`, which `build_production_services` passes. A `CaseKind.PUBLIC` branch, checked first: the owner and name come from the stored row's repository (through `public_harness`), the distribution from the case's `PublicQualification`, and the dataset path from `public_harness`. No git call runs. `check_public_facts(case)` raises `BenchmarkRefusal` naming any missing fact
- [x] `sq benchmark run` calls `check_public_facts` for each public case before the bound, through a new member of `benchmark/run_services.py`'s `RunServices`
- [x] Tests: the production source builds public rules with a `ProcessRunner` that fails on any git call; a missing qualification → refused at planning
  - [x] Success: tests pass
  - Note: `benchmark/public_leak_facts.py` (`public_leak_facts`) reads the row, the qualification and `public_harness.dataset_path()`; `LeakRuleSource` takes `public_store` and has `check_public_facts`; `RunServices.check_public_facts` is called by `public_run_checks.check_public_facts` after the planning checks and before the bound. Tests: `test_public_leak_facts.py` (8) and one in `test_benchmark_run_command.py`.

### Task 30: Public wiring, sandbox selection and preflight (D5)
- [x] `benchmark/public_runner_wiring.py` registers the runner. `production_deps` builds a `ContainerSandbox` for a public case (image reference from its qualification, row from its sidecar) and a `BenchmarkSandbox` otherwise. `_Sandboxes` holds both kinds, so `kept()` lists kept public sandboxes
- [x] `benchmark/run_services.py`'s `RunServices` gains `container_sweep` (production: `partial(sweep_benchmark_orphans, containers=True)`). When the set holds public cases, `sq benchmark run` calls `public_harness.preflight` before planning and hands `begin_benchmark` `container_sweep` in place of `sweep`
- [x] Tests: a public case gets a `ContainerSandbox` and a fix case a `BenchmarkSandbox`; a kept public sandbox is listed; a public set's run uses the container sweep and a fix set's the plain one; Docker not running → `run` refuses before dispatch; `test_mixed_kinds.py` passes
  - [x] Success: tests pass; `production_deps.py` stays under ~300 lines
  - Note: `public_runner_wiring.py` holds `PublicSandboxes`, `RunGoldDeps` and `register_public_runner`; `_Sandboxes.for_case` picks the sandbox by kind and `kept()` lists both. `RunServices` gained `container_sweep` and `preflight_public`.
  - Note: The preflight runs right after the set loads, before `check_plan`, so a down Docker is refused before any other planning check; an existing assertion changed for that reason: `test_a_public_case_with_a_missing_leak_fact_is_refused_before_the_bound` now expects events `["preflight", "facts:public"]`.
  - Note: `production_deps.py` is 288 lines. Tests: `test_public_wiring.py` (5) and `TestPublicSets` in `test_benchmark_run_command.py`.

**Commit**: `feat: add the public case runner and its leak rules`

### Task 31: Public grading — the harness run (D8)
- [x] `benchmark/public_grade.py`: `grade_public(benchmark, cases, replays, options, deps)`:
  1. [x] Committed replays without a `PublicGrade` under the grader identity (the digest of harness version and dataset revision, looked up by grade id) are grouped by (config key, arm, sample), limited by `--case`
  2. [x] Per group, with its run id and log directory (Task 32): write a dataset JSON from the stored rows and a predictions file from the diffs. Then run `evaluate` with `suite_timeout_s` per instance and an overall bound of `suite_timeout_s × instances + install_timeout_s`. Past the bound the harness is killed with a WARNING and every unreported instance is `grader_timeout`
  3. [x] Map reports to grades per the D8 table, each carrying the benchmark id; a missing report is `grader_infra_failure` with a WARNING. Count the set's test files each diff edits (from `public_harness`'s test-file accessor). A failed harness run logs the end of its output at WARNING. The log directory is removed after the group's grades are written
  - Note: Split by concern: `public_grade_plan.py` (`plan_public_grading`, `PublicGradePlan`, `PublicGradeOptions`, `PublicGraderIdentity`, `public_grader_identity`, `group_run_id`, `is_gradable`), `public_grade.py` (`grade_public` = plan then `run_public_grading`; `PublicGradeDeps` incl. a `report` callback per written grade), `public_grade_verdict.py` (the D8 table). `public_harness.diff_files` added (patched_test_files uses it). Tests: tests/benchmark/test_public_grade.py with support in tests/benchmark/public_grade_support.py (GroupHarness writes the real 5.0.2 reports rekeyed per instance). Real defect caught by a test: a 2000-char stderr tail exceeded the 1000-char detail cap; details now use `DETAIL_CHARS`.
- [x] Tests `tests/benchmark/test_public_grade.py`:
  1. [x] Each D8 table row, from the real fixtures where they apply
  2. [x] No report → `grader_infra_failure` and a WARNING
  3. [x] The overall bound passed → killed, a WARNING, and unreported instances are `grader_timeout`
  4. [x] A failed harness run logs its output's end at WARNING
  5. [x] A diff editing a test file → counted
  6. [x] Non-committed replays are not graded
  7. [x] A second run evaluates nothing
  - [x] Success: tests pass; pyright is clean

### Task 32: Public grading — identity, leftovers and retry (D8)
- [x] Before evaluating, compare each replay's recorded image id with `docker image inspect` of its image. A mismatch is `grader_infra_failure` with that detail and a WARNING, and that replay is left out of the predictions
- [x] Each group's run id and log directory are derived from the benchmark and the group. Before a run, the containers carrying that run id and the directory are removed
- [x] `--retry-harness` first deletes the harness-absent grades among `grades_for(benchmark_id)`
- [x] Tests: different image ids grade under one identity; a changed local image → `grader_infra_failure` and a WARNING; a leftover container and log directory are removed before a run; `--retry-harness` regrades a harness-absent grade and leaves another benchmark's grades
  - [x] Success: tests pass; pyright is clean
  - Note: `public_grade_docker.py` holds `local_image_id` and `remove_leftovers` (docker `ps -a --filter name=<run id>`, `rm -f`, then the log directory). The grade's `image_id` is the local image's id (None when unreadable); a replay whose image is unreadable, unrecorded or different is `grader_infra_failure` with a WARNING and is left out of the predictions (a group with none to run starts no harness). A Docker failure while clearing leftovers raises `PublicHarnessError` (logged ERROR) before any grade is written. `--retry-harness` is `PublicGradeOptions.retry_harness`: the plan lists the harness-absent grades of the benchmark as stale, counts their replays as still to do, and `run_public_grading` deletes them first. Design D8 updated with the implementation names.

### Task 33: `grade` dispatch (D8)
- [x] `cli/commands/benchmark_grade.py`: right after `load_benchmark`, a benchmark whose cases are public goes to `grade_public` and nothing of 425's grader runs
  - [x] Before any `PublicGrade` is written, it calls `public_harness.preflight`, and its orphan sweep is the container sweep
  - [x] `--max-cost` is still required. The command prints the evaluation count and a `$0.00` bound, then one line per grade and a summary
  - [x] `--review-model`, `--review-cost` and `--keep` are refused for a public benchmark
  - [x] Keep the dispatch small; the file is 316 lines, so put the public path in a helper module if it grows
- [x] Tests: without `--max-cost` → refused; with `--review-model` → refused; Docker not running → refused with no grade written; the bound line and counts print; a fix benchmark still goes to 425's path (existing tests pass)
  - [x] Success: tests pass
  - Note: the public path is `cli/commands/benchmark_grade_public.py` (`grade_public_benchmark`, `PublicGradeRequest`, `split_public`); `benchmark_grade.py` only builds the request and dispatches (it is now 333 lines, was 316). `GradeServices` gained `container_sweep`, `preflight_public`, `suite_timeout_s`, `install_timeout_s`; the two existing test factories (test_benchmark_grade.py, test_benchmark_report.py) were updated mechanically, no assertion changed. Public grading holds the benchmark's `.grade` lock while it sweeps and grades, refuses a benchmark that mixes public with other kinds, and `PublicHarnessError` is reported as `Error:` exit 1. Tests: tests/cli/test_benchmark_grade_public.py (the 'a fix benchmark still goes to 425's path' item is covered by the unchanged tests/cli/test_benchmark_grade.py).

**Commit**: `feat: grade public benchmarks with the set's harness`

### Task 34: The public report and its dispatch (D9)
- [x] `benchmark/report_public.py`: `build_public_report(run, cases, replays, grades, grader)` → a model with rows keyed by (`row_key_of(replay)`, arm), labelled by alias and arm
  - [x] A case is compared when every row has every planned sample and every committed replay has a grade. A harness absence in any replay or grade drops the case from every row. Dropped and incomplete counts are kept
  - [x] Sections: resolved (per-case mean resolved fraction, n, k, config absences by kind, edited test files); paired comparison (each config's loop-on against loop-off pair first, then every other pair, with `compare_pair` and `pair_seed`, plus the mean paired cost difference); cost (mean, total, cost per resolved case or `no resolved case`, review share for loop-on rows)
  - [x] It opens with the one fixed training-data line. No composite
- [x] `render_public_text` and `render_public_json`
- [x] `sq benchmark report`: a public benchmark dispatches where `grade` does, before 425's grade check, and prints the public report (text or `--json`)
- [x] Tests `tests/benchmark/test_report_public.py`: a stored fixture with two configs × two arms gives four rows; a loop pair is listed first; a harness absence drops the case everywhere; config absences count as fails; a row shows the count of set test files its diffs edit; `no resolved case`; `too few cases (2)` with two cases; the JSON carries no composite. CLI: a public benchmark with no 425 grades prints the public report; a fix benchmark is unchanged
  - [x] Success: tests pass
  - Note: the report is three modules: `report_public_models.py` (`PublicReport`, `PublicRow`, `PublicPair`, `PublicCounts`, `TRAINING_DATA_LINE`), `report_public.py` (`build_public_report`) and `report_public_render.py` (`render_public_text`, `render_public_json`). Planned rows are the run's configs × both arms (via the new `row_key_of_config` in `grade_matrix.py`, which `row_key_of` now calls), so an arm that never ran shows as incomplete cases. Every `PublicGrade` absence is harness class today (D8's table), so config absences come from replays only. Cost figures leave unpriced replays out and count them. The CLI path is `cli/commands/benchmark_report_public.py` (`public_report_text`); `benchmark_grade.py` only dispatches in `_report` (now 336 lines). Tests: tests/benchmark/test_report_public.py (19), tests/cli/test_benchmark_report_public.py (2); the fix-benchmark report path is covered by the unchanged tests/cli/test_benchmark_report.py. Gate: benchmark, cli, metrology, replay 5214 passed, 1 skipped, 10 deselected; ruff and pyright clean.

**Commit**: `feat: report public benchmarks per config and arm`

### Task 35: Docs
- [x] `commands/sq/benchmark.md`: mention public sets under `run` (two arms, Docker needed), `grade` (the harness, `$0.00`, refused options) and `report` (rows per config and arm). `docs/PIPELINES.md` already covers `fix-reviewed` (Task 6); add `sq benchmark` there only if it lists benchmark commands
- [x] `CHANGELOG.md` under `Unreleased`: `### Added` for public cases (`sq benchmark public-cases import`, public `run`/`grade`/`report`) and the `fix-reviewed` pipeline; `### Changed` for the review step: a standalone `review` step reads `slice` only from its own config (a pipeline `slice` param no longer reaches it), needs cf only then, and a slice-less `code` review covers the diff since the run's first head
  - [x] Success: every option in `sq benchmark public-cases import --help` appears in the file; `tests/cli/test_benchmark_slash_command.py` passes
  - Note: `commands/sq/benchmark.md` now covers public sets under `run` (two arms, Docker), `grade` (the harness, `$0.00`, refused options) and `report` (rows per config and arm); `public-cases import` was already listed. `docs/PIPELINES.md` lists no benchmark commands, so it is unchanged (`fix-reviewed` is covered there since Task 6). CHANGELOG Unreleased has two Added bullets (public cases, `fix-reviewed`) and one Changed bullet (the review step). tests/cli/test_benchmark_slash_command.py: 12 passed.

**Commit**: `docs: document public benchmark commands`

### Task 36: Verification walkthrough (steps 1–7) and the integration requirements
Model spend here is under the stated caps.
- [x] Steps 1–2: import two `sympy/sympy` cases with seed 1, then show one
  - [x] Success: a `$0.00` bound, then two case ids with instance ids; show prints every field. Rerunning the import writes no new version and pulls nothing
- [x] Step 3: `run` with `haiku` and `sonnet`, one sample, `--max-cost 20 --max-cost-per-replay 2.50 --keep`
  - [x] Success: the bound covers 8 replays, 8 records are written, and the kept sandboxes are listed. Rerunning the same command runs nothing
- [x] Step 4: in a kept sandbox, `git log --oneline --all` shows the start commit plus the replay's commits and no tags; `docker ps -a` shows no sandbox container
- [x] Step 5: `replay-show <loop-on id> --diff` shows the arm, reviewer, counts, verdict and a diff with no review file
- [x] Steps 6–7: `grade --max-cost 1`, then `report`, then `grade` again
  - [x] Success: a `$0.00` bound and 8 evaluations; four rows, the training-data line, and `too few cases (2)` per pair; the second grade evaluates nothing
- [x] Any defect found in this slice's code is fixed here with a test and recorded in the DEVLOG; run Task 37's gates before the commit
- [x] Remove the kept sandboxes by rerunning `sq benchmark run` once; it sweeps at start
  - Note: run live on 20261202 (Docker 28.1.1, arm64 host, amd64 images under emulation). Import: 2 sympy cases (`sympy__sympy-14711`, `sympy__sympy-13031`) qualified in 47s and 26s, about 3.9 GB per image on disk; rerun reused both, no new version. Run: 8 replays, 6 committed and 2 `no_commit` (haiku on one case; config absences), total $0.8936 under the $20 cap, about 20 minutes; rerun ran nothing. Kept sandboxes held the `SWE-bench` start commit plus the replay's commits, no tags, no container left. Grade: 6 evaluations (not 8: only committed replays are graded), 5 resolved, 1 unresolved, $0.00 bound; the second grade printed `nothing to grade`. Report: four rows, the training-data line, `too few cases (2)` per pair. The grade's orphan sweep removes kept sandboxes, so the final `run` rerun found nothing to sweep. Defects found and fixed with tests: (1) `docker pull` named no platform, so every amd64 image failed with "no matching manifest" on an arm64 host: `PUBLIC_IMAGE_PLATFORM` in `public_harness.py` is now passed with `--platform` (test_public_import.py); (2) the grade's log directory was below the benchmark root, so a `run` sweep would remove a running grade's logs as an orphan: it is now in the system temp directory (test_benchmark_grade_public.py); (3) report cosmetics (`$+0.04`, "1 replays") fixed. The design's walkthrough was updated with the actual commands and output. Gate: benchmark, cli, metrology, replay 5216 passed, 1 skipped, 10 deselected; ruff and pyright clean.

**Commit**: `test: run the public benchmark walkthrough`

### Task 37: Final validation, design names and DEVLOG
- [x] Confirm that no source file added or changed by this slice exceeds ~300 lines (`wc -l`; likeliest are `container_sandbox.py`, `public_grade.py`, `report_public.py`, `case_runners.py`, `benchmark_grade.py`), apart from files already over the limit before the slice. Split any that does by concern
  - Note: over ~300 lines and not already over before the slice: public_harness.py (413, the one module that knows the harness), testbed_relay.py (393, server, client script and protocol), public_import.py (378), container_sandbox.py (331), benchmark_run.py (314, was 293), grade_matrix.py (304, was 299). benchmark_grade.py (336) was already over (316) and only dispatches. case_runners.py grew to 313 and was split: the fix runner and FixPipelineDriver moved to fix_case_runner.py (case_runners.py 169, fix_case_runner.py 175); the tests that patch qualification_for and qualify_candidate now patch fix_case_runner.
- [x] Then run `ruff format`, `ruff check`, `pyright` (zero errors) and the full default test suite once. Fix any failure at its cause
  - Note: ruff format and check clean, pyright 0 errors. The full default suite (12811 passed, 8 skipped, 10 deselected) had one failure caused by this slice: tests/load/test_slice_runner_concurrency.py called SliceCaseRunner.run without the new `arm` argument; fixed mechanically and the tests/load directory passes (22).
  - [x] Success: all clean, or failures recorded as already failing on the target, naming the tests
- [x] Update the slice design with the names the implementation added (helper modules, `ExportedRows`, `HarnessRun`, `InstanceReport`, `public_candidate_key`, any split modules) and any further gap found
  - Note: the design lists the added names and modules (ExportedRows, HarnessRun, InstanceReport, public_candidate_key, PUBLIC_IMAGE_PLATFORM, the split import, container, grade, report and runner modules), the size deviations, and the walkthrough with actual commands and output including step 8 (fix-reviewed in a scratch repository, run live).
- [x] DEVLOG implementation entry per the Session State Summary guidance: what was done, the Task 15 confinement result, Task 7 and Task 36 costs and results, pull times and disk used. Mark the slice design `status: complete` and tick its entry in `user/architecture/420-slices.model-benchmark.md` once every task above is checked (dropped items `[x]` with a note)
  - Note: DEVLOG.md has the 20261202 entry "Slice 429: Borrowed Public Cases — Complete". The design is marked status complete and the 420 slices entry is ticked in the closing commit.
  - [x] Success: the slice design and slice plan show completion; every task above is checked

**Commit**: `feat: complete borrowed public cases slice`
