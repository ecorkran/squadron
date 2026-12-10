---
docType: tasks
slice: head-to-head-slice-comparison
project: squadron
lld: user/slices/428-slice.head-to-head-slice-comparison.md
dependencies:
- 421
- 424
- 426
- 429
projectState: Slices 421–427 and 429 are implemented (src/squadron/benchmark holds
  the sandbox, case records, fix pipeline, replay runner, grader, diff judge, public
  cases and the old report). Slice 428 design written (revision 2). Version 0.25.4.
  main is the target unless cf config get git.integration_branch says otherwise.
dateCreated: 20261208
dateUpdated: 20261208
status: not_started
turns: 53
promptTokens: 5789234
cachedTokens: 5612007
cacheWriteTokens: 177133
completionTokens: 72822
durationSeconds: 972.3
costUsd: 10.503288
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-5:
    rounds: 2
    costUsd: 10.503287999999996
    completionTokens: 72822
revision_number: 1
---

## Context Summary
- Working on slice 428: the benchmark stops qualifying cases and grading them against tests. Every writer replays a completed slice through `P6` with review (`sq run --until revise-code`), and a blind judge compares results in pairs, with the shipped code as one more contestant. Design: `user/slices/428-slice.head-to-head-slice-comparison.md`; its D-numbers (D1–D14) are cited and not repeated. Task 1 writes the corrections found while checking this plan against the code into the design; every later task follows the corrected design.
- Order: design corrections, branch and test support (Tasks 1–2); `--until` (Tasks 3–6); one checkout per project (Tasks 7–8); grader commands from the tree (Task 9); the git-only build and `sample` (Tasks 10–12); reviewer helpers, re-qualification removal, pauses, the review-loop arm, first-review diff, leak flag, changed-setup refusal (Tasks 13–19); old report removal, then the estimate and reference drop, then grade reduced to counts (Tasks 20, 21a, 21b); deletion of the fix kind and the qualification stack, then the case fields (Tasks 22–25); judge (Tasks 26–29); `judge-check` (Task 30); report (Tasks 31a–31c, 32); `prune-legacy` (Task 33); docs and validation (Tasks 34–35); the pilot ranking (Task 36). Model calls: Task 36 runs the benchmark; Task 29 makes one pre-authorized recording call to `sol` (well under $1) to capture a fixture. Nothing else calls a model.
- Deletion rule for Tasks 20–24: delete a listed module with its tests in the named task; if a module that stays still imports it at that point, keep it until Task 24 and note it under the task. At every commit marker the public tests pass (`test_public_*`, `test_report_public`, `tests/cli/test_benchmark_report_public.py`).
- **Order differs from the design's suggested order, on purpose.** The grade path still collects baseline node ids through the trace plugin in `python_fairness` (`grade_services._collect_node_ids`) and injects hidden tests through `python_injection`; the kept slice runner, slice build and `benchmark_slice` import `slice_qualify*`; the old report reads `case_drops`, `GradeResult.passed` and the estimate. So the slice path is rewritten and grading reduced before the modules they use are deleted. Task 1 records this order in the design.
- Paths: source paths are relative to `src/squadron/`. Test, doc and `pyproject.toml` paths are relative to the repository root.
- Shared names, each defined once and imported: `RUN_UNTIL` (`pipeline/control_params.py`); `UNTIL_FLAG` (`pipeline/until.py`); `SLICE_UNTIL_STEP` beside `SLICE_PIPELINE` (`benchmark/slice_runner.py`); `ProducerOutcome.USAGE_LIMIT` (`metrology/benchmark_replay_enums.py`); `FIRST_REVIEW_SUFFIX` and the pair-state enum (`benchmark/diff_pairs.py`); the reason and quote bounds beside `JudgeReason` (`metrology/slice_case_models.py`); the `judge-check` answer keys (`benchmark/judge_check.py`); the legacy record type names (`benchmark/legacy_prune.py` only). Never compare against a literal.
- Existing tests follow one rule. Mechanical updates (a changed signature, a moved or deleted name, a removed field, protocol member or record, a pinned set, count or text) are made in the task that makes the change. A test may change what it asserts only where a named decision reverses the behavior it pins, and the implementer notes each such test under its task. A test of a deleted module or of removed behavior is deleted with it. Examples are named in tasks; they are not complete lists.
- Failure modes (review rule): each new I/O path has a test asserting an observable signal (a WARNING or ERROR log plus a recorded outcome, a printed reason or a raised error): a git call that fails in the build, a missing first-review `sha`, a usage-limit pause, a store write failure in `judge-check` and `prune-legacy`, a closed or interrupted terminal in `judge-check`. Each test task names the signal it asserts.
- Pyright covers `src` only. Gates before every commit: `ruff format`, `ruff check`, `pyright` (zero errors) and the touched area's tests; group-ending commits also run `pytest tests/benchmark tests/cli tests/pipeline tests/metrology -q`. No test makes a model call. Nothing here pushes or merges. Effort 5/5. Next planned slice: a later slice adds writers that are not Claude models (no index yet).

## Tasks

### Task 1: Correct the design and create the slice branch
- [x] Read the target with `cf config get git.integration_branch` (its value, or `main` when empty) and check it out. The design correction is planning work, so it commits on the target (git rules); the slice branch is cut after that commit so it starts from the corrected design
- [x] Edit `user/slices/428-slice.head-to-head-slice-comparison.md` on the target so it states each correction below. These bullets are the spec for the edits; afterwards the design holds them, not this file
  - **Development Approach.** Replace the suggested order with: (1) `--until`; (2) `case_repos` and the store from the command's directory; (3) grader commands from the tree; (4) the git-only build and `sample`; (5) reviewer helpers, re-qualification and case-drop removal, pauses by checkpoint kind, the review-loop arm, first-review diff, leak flag, changed-setup refusal; (6) old report removal, then the estimate and reference drop, then grade reduced to counts; (7) deletion of the fix kind and the qualification stack, then `BenchmarkCase` fields; (8) judge, `judge-check`, report; (9) `prune-legacy`; (10) the first ranking. Why: the grade path uses the trace plugin and hidden injection until D9 lands, and the slice path uses `slice_qualify*` until D1 and D5 land. Between the old report's removal and the head-to-head report, `sq benchmark report` on a slice benchmark refuses with a named error
  - **D1.** `no_slice_plan_at_fork` is raised by `slice_task.task_text_at`, and that check is removed there with `_plan_lists`; `no_regression_signal` is defined in `metrology/slice_case_models.py` and used only by `slice_qualify_run` (deleted). The build does not use `slice_discovery.discover`; it is deleted with its result types. `parse_source_ref` is defined in `slice_qualify_run.py` today and moves into `slice_case_build.py`
  - **D2.** No stored public case JSON from 0.25.2 exists in the repo; Task 2 writes one from tag `v0.25.2` to `tests/metrology/fixtures/public_case_v0_25_2.json`
  - **D3.** A legacy grade is a `reference_grade` or `implementation_grade` whose raw `grader.grader_version` is below `GRADER_VERSION`, which D9 raises to 3; absence-only grades of the old version are legacy too
  - **D5.** The classifier is `replay_outcome.classify_producer_run`. `RequalifyCache` is in `replay_deps.py`. `P6`'s top-level step names are `branch-0`, `implement-1`, `close-out`, `revise-code`, `devlog-4`, `branch-5`, `summary-6` (unnamed steps are `{type}-{index}`); walkthrough step 4's plan lists the first four. `--until` is applied at every place `run.py` loads a definition, as the producer-only transform is (`narrow_for_params` on resume and in `_run_pipeline`/`_run_pipeline_sdk`, `apply_producer_only` on the dry-run, prompt-only and standard paths). The kind of a paused state comes from a new public `run_outcome.checkpoint_kind(state)`, and its reset time from `run_outcome.usage_limit_resets_at(state)`; `classify_producer_run` calls them itself. A usage-limit replay's `failure_detail` holds the reset time; the run stops `partial` (exit `EXIT_PARTIAL`) and `run --retry-harness` runs the replay again. Public replays record their reviewer as today (alias from the `review-model` param, model from the first review call). Slice replays pass the resolved `LoopReviewer` (which gains `recipe: bool`) to `classify_producer_run`, and `review_loop_outcome` takes its alias and model from it, with `effort_sent` `None` for a recipe. `RunServices.loop_reviewer` takes the case kind; the slice runner resolves from `P6` with the same loader, classifier and config resolver the public runner gets
  - **D7.** `absence_and_detail` is in `replay_records.py`
  - **D8.** The harness-absent case list is `JudgePlan.harness_absent` (`diff_judge_plan.py`); `case_judgeable` and `Judgeability` are in `diff_pairs.py`. A pair's state, first match wins: a harness-absent side → skipped; a before/after pair whose replay is absent or has no `first_review_diff` → unknown; a config-absent side → forfeit; identical normalized diffs → unchanged; otherwise judged. Before-review results are their own contestant kind and are paired only with their own replay's final result. `combine`, `judge_pair` and the Bradley-Terry fit are in `replay/judge.py`, `replay/judging.py` and `replay/bradley_terry.py`. Bounds: reason text 1000 characters, each quote 4000
  - **D9.** `GradeResult` has no suite fields today; `suite_passed`, `suite_failed` and `suite_errors` are added. The suite run is split by whether each test's file path exists in the start commit's tree (`run.start.list_paths()`). The snapshot is taken before the test restore, as today, so it measures the result's own tree. `restore_tests` is unchanged: it restores each start test file the result modified or deleted, so every start test file runs as at the start commit. `GRADER_VERSION` becomes 3. Baseline node-id collection (`grade_services._collect_node_ids`, which runs the trace plugin) is removed. `inject_hidden` leaves `GradingAdapter` and `python_grading`. `GradingAdapter` gains `grader_commands(tree)`, which `grade_checks` uses instead of `case.grader_commands`. `benchmark.target_pass_rate_difference` is read only for the estimate and is removed with `grading_config.check_target_difference`
  - **D11.** No comparison of the recorded squadron version exists today; it is new. 426's paired statistic is `paired_stats.compare_pair` over per-case `d = 2·share − 1` with `pair_seed`, as `pairwise_report._pairs` computes it; the head-to-head report computes it itself, since `pairwise_report` is deleted. `h2h_report` may be split into `h2h_report_models.py`, `h2h_report.py` and `h2h_report_render.py` to keep files near 300 lines
  - **D12.** `derive_project_id` is in `metrology/identity.py`. `RepoOption` moves from `benchmark_fix_cases.py` to `cli/commands/benchmark_common.py` as a repeatable option. `make_sandbox_factory` is deleted (the build has no sandbox)
  - **Patterns.** `is_test_side` and `is_test_source` move with their private helpers to a new `benchmark/python_test_side.py`. `registry.fix_case_adapter_for` and `FixCaseAdapter` are deleted. `run_for_harness` is deleted with `fairness`
  - **Migration Plan.** Add `slice_task`, `grading_adapter` and `grading_config` to the consumers updated. Add to tests: helpers in `test_fix_case_runner.py` that kept tests import (`fix_case`, `CAPS`, `CONFIG`, `SQ_PATH`, `FakeSandbox`, `RecordingInvoker`) move to `tests/benchmark/runner_support.py`; `report_support.config()` moves to `tests/benchmark/bench_config_support.py`; `test_python_grading_clashes` is deleted with injection; `test_grade_runner_resume` loses its estimate cases; `tests/load/test_slice_runner_concurrency.py` is updated. Docs: `commands/sq/benchmark.md`, `commands/agents/sq-benchmark/SKILL.md`, and `benchmark_run.py`'s message naming `fix-cases build`. `pyproject.toml`: the pyright `executionEnvironments` entry for `pytest_trace` goes, and the `addopts` comment about tracing squadron's suite is corrected
  - **Test Cases.** Add: `--until` with `--producer-only` → refused before anything runs
  - [x] Success: on the design, `grep -n "classify_producer_run"`, `grep -n "python_test_side"` and `grep -n "public_case_v0_25_2"` each find a line, and the Development Approach lists `--until` first

**Commit**: `docs: correct slice 428 design from the task breakdown`

- [x] `git checkout -b 428-slice.head-to-head-slice-comparison <target>`, or switch to the branch if it exists
  - [x] Success: `git branch --show-current` prints the slice branch

### Task 2: Test support and the 0.25.2 public case fixture
- [x] Move, unchanged, the helpers kept tests import from `tests/benchmark/test_fix_case_runner.py` (`fix_case`, `CAPS`, `CONFIG`, `SQ_PATH`, `FakeSandbox`, `RecordingInvoker`) into `tests/benchmark/runner_support.py`, and repoint their importers (`test_public_wiring`, `test_replay_one`, `test_bench_runner_run`, `test_production_deps`, `test_benchmark_run_command`, `test_bench_refusals`, `test_public_leak_facts`, `test_public_runner`, `interrupt_support`; find the rest with `grep -rn "test_fix_case_runner import" tests`)
- [x] Move `config()` from `tests/benchmark/report_support.py` into `tests/benchmark/bench_config_support.py` and repoint `diff_judge_support`, `pairwise_support` and `tests/cli/test_benchmark_judge.py`
- [x] Write `tests/metrology/fixtures/public_case_v0_25_2.json`: in a temporary worktree of tag `v0.25.2` (`git worktree add <tmp> v0.25.2`), run one `uv run python -I` call that builds a public `BenchmarkCase` with `public_import.build_public_case`'s field values (real-looking start sha, task text, five empty test-set fields) and writes the `MetrologyRecord` envelope as the store writes it. Commit only the JSON; remove the worktree (`git worktree remove <tmp>`)
- [x] `tests/metrology/test_public_case_fixture.py`: the fixture loads under the current model and its id equals `compute_case_id` of its content
  - [x] Success: `pytest tests/benchmark tests/cli tests/metrology -q` passes; `git worktree list` shows no temporary tree

**Commit**: `test: move shared runner helpers and add a 0.25.2 public case fixture`

### Task 3: The checkpoint kind of a paused state (D5)
- [x] `pipeline/run_outcome.py`: add public `checkpoint_kind(state) -> CheckpointKind | None` (the paused step found as `checkpoint_document` finds it, then `_checkpoint_kind`; `None` when the state is not paused) and `usage_limit_resets_at(state) -> str | None`; `checkpoint_document` uses both. No loader is needed
- [x] Tests in `tests/pipeline/test_run_outcome.py`, reusing that file's existing exhausted-loop state: `checkpoint_kind` gives `LOOP_EXHAUSTED` for it, `AGENT_QUESTION` for a writer's question, `AWAITS_HUMAN` for an `awaits_human` action and `None` for a completed run; `usage_limit_resets_at` gives the reset time of a usage-limit pause
  - [x] Success: tests pass; pyright is clean

### Task 4: The `--until` definition transform (D5)
- [x] `pipeline/control_params.py`: `RUN_UNTIL = "run_until"`, added to `RESERVED_PARAMS`
- [x] `pipeline/until.py`: `UNTIL_FLAG = "--until"`; `UntilError` (a named error); `until_definition(definition, step_name) -> PipelineDefinition` keeps top-level steps up to and including the named one (`dataclasses.replace`, as `producer_only.producer_only_definition` does). A name that is not a top-level step name raises `UntilError` naming the step and listing the top-level names; a step inside a loop body is not top-level and is refused
- [x] Also `narrow_until_for_params(definition, params)`: applies the transform when `params` carry `RUN_UNTIL`, otherwise returns the definition unchanged
- [x] Tests `tests/pipeline/test_until_definition.py`: `P6` until `revise-code` keeps `branch-0`, `implement-1`, `close-out`, `revise-code`; until the last step keeps all; an unknown name and a loop-body name (`revise-code`'s inner `review`) raise `UntilError` naming it; params without the key leave the definition unchanged; `tests/pipeline/test_control_params.py` gains `RUN_UNTIL` in its reserved set (mechanical)
  - [x] Success: tests pass; pyright is clean

### Task 5: `sq run --until` (D5)
- [x] `cli/commands/run.py`: add the `--until STEP` option (declared with `UNTIL_FLAG`). Before anything runs, refuse `--until` with `--producer-only`, and refuse a name `until_definition` rejects, both as `typer.BadParameter` naming the cause. A fresh run stores the value in params under `RUN_UNTIL`
- [x] Apply `narrow_until_for_params` at every definition load where the producer-only transform is applied today: beside `narrow_for_params` in `_load_run_definition` (resume), `_run_pipeline` and `_run_pipeline_sdk`, and beside `apply_producer_only` in the `--dry-run` path, `_handle_prompt_only_init` and standard execution. A resume whose stored step no longer exists fails with the same "pipeline changed shape" error producer-only gives: `_load_run_definition` catches `UntilError` where it catches `ProducerOnlyError`. Keep the additions to small helpers; `run.py` is already over the size limit, so put any helper body in `pipeline/until.py` or a new `cli/commands/run_until.py`
- [x] `-p run_until=…` is refused by the existing reserved-key check; no new code
  - [x] Success: `sq run P6 --help` lists `--until`; pyright is clean

### Task 6: `--until` tests (D5)
- [x] `tests/cli/test_run_until.py`, using the executor with scripted dispatch and review actions as `tests/cli/test_run_producer_only.py` does:
  1. `--until revise-code` on a P6-shaped fixture runs branch, implement, close-out and the loop, and no devlog, merge or summary action runs
  2. A run paused inside the loop and resumed with `--resume` still stops after `revise-code`
  3. `--until` naming a loop-body step, or an unknown step, is refused before the first step (no action runs)
  4. `--until` with `--producer-only` is refused before anything runs
  5. `-p run_until=x` is refused as a reserved key
  6. `--dry-run --until revise-code` lists the four steps and nothing after
  7. `--producer-only` runs without `--until` behave as before: the existing `test_run_producer_only*.py` files pass unchanged
  8. Resume of an `--until` run whose stored step is no longer a top-level step of the pipeline → the "pipeline changed shape" error, no action runs
  - [x] Success: `pytest tests/cli tests/pipeline -q` passes

**Commit**: `feat: add sq run --until to stop a pipeline after a named step`

### Task 7: One checkout per project, store from the command's directory (D12)
- [x] `benchmark/case_repos.py`: `CaseRepos` built from a sequence of paths: maps `derive_project_id(path)` to the path. Two paths of one project raise a named error naming the project and both paths. `checkout_for(case)` returns the path or raises a named error naming the case's project. `refuse_unmatched(cases)` checks every case before any dispatch
- [x] `cli/commands/benchmark_common.py`: move `RepoOption` here from `benchmark_fix_cases.py` as a repeatable `list[Path]` option, and repoint `benchmark_slice.py` and `benchmark_fix_cases.py`. `open_store` takes the command's directory (`Path.cwd()`), not a repo; update every caller (`grep -rn "open_store(" src/squadron/cli`; `benchmark_public_cases.py` and `benchmark_replay_show.py` among them)
- [x] `benchmark_run.py`, `benchmark_grade.py` (`grade`) and `benchmark_judge.py`: take `--repo` through `RepoOption` (`grade` and `judge` replace their inline repeatable option); build `CaseRepos`; call `refuse_unmatched` on the plan's cases before the bound is printed; pass the command's directory to `open_store`, `production_deps.build_production_services`, `grade_services.build_production_grade_services` and `judge_deps`, so store and benchmark settings come from there
- [x] Take each case's checkout from `CaseRepos`: `production_deps._Sandboxes`, `LeakRuleSource` (every branch that reads `repo_root`), `grade_services._Sandboxes` and `make_deps`, `grade_prepare.subject_diff`'s `repo_root_for`, and `diff_judge_reference.ReferenceDiffReader` (replace its `repos` dict). `judge`'s existing project rule now goes through `CaseRepos`
- [x] Mechanical updates to callers and tests of the changed signatures (`test_production_deps`, `test_benchmark_run_command`, `tests/cli/test_benchmark_grade.py`, `tests/cli/test_benchmark_judge.py`, `test_diff_judge_*` among them)
  - [x] Success: pyright is clean

Decision: the fix-cases commands keep their own single-valued `--repo` option and `benchmark_slice.py` keeps importing it until Task 10 rewrites `build` with the repeatable `RepoOption`.

Decision: `run` does not demand a `--repo` for public cases (they replay in containers); a public case's leak rules protect the first `--repo` given (`CaseRepos.first_checkout`).

Decision: `report` and `replay-show` read stored records only and lost `--repo`; the services' `repo_root` field is renamed `command_dir`; plan_grading/plan_judge take `repos: CaseRepos` instead of project-id sets.

Decision: until Task 14 removes re-qualification, `production_deps` hands the slice and fix runners' qualification deps the first checkout.

### Task 8: Checkout map tests (D12)
- [x] `tests/benchmark/test_case_repos.py` and additions to the CLI tests:
  1. `--repo` given twice for one project → refused, naming the project
  2. A case whose project no `--repo` matches → `run` refuses before any dispatch (no sandbox created), naming the project; the same for `grade` and `judge`
  3. `run --repo A --repo B`, then `judge --repo B --repo A` from one directory, with `metrology.store_dir` set differently in A and B → both use the directory's store and settings
  4. Order of `--repo` does not change which checkout a case gets
  - [x] Success: `pytest tests/benchmark tests/cli -q` passes

**Commit**: `feat: map each case to its project's checkout and read the store from the command directory`

### Task 9: Grader commands from the tree being measured (D2, D9)
- [x] `benchmark/grading_adapter.py`: add `grader_commands(tree: Path) -> tuple[GraderCommand, ...]` to the protocol; `python_grading.PythonGradingAdapter` implements it with `python_tree_files.grader_commands_for`
- [x] `grade_checks.py`: resolve the lint and type commands from the adapter on the tree being graded, not from `run.case.grader_commands`
- [x] Update grading doubles that implement the protocol (`grade_support`, `grading_fixtures` among them)
- [x] Tests in `tests/benchmark/test_grade_one_snapshot.py` or a new `test_grade_commands.py`: a tree whose `pyproject.toml` sets lint and type commands is measured with those; a case whose stored `grader_commands` differ is still measured with the tree's
  - [x] Success: `pytest tests/benchmark -q -k grade` passes; pyright is clean

**Commit**: `refactor: resolve grader commands from the measured tree`

### Task 10: The git-only slice build (D1)
- [x] `benchmark/slice_discovery.py`: remove the merge check (`_merges_on_branch`, `BRANCH_CONTAINS_MERGES`) and the multiple-landing rejection; a slice with several landings uses its first landing (oldest by landing order). Keep `has_code_change`. Delete `discover` with `SliceRejection`, `SliceHarnessFailure` and `DiscoveryResult` (the build does not use them)
- [x] `benchmark/slice_task.py`: remove the `NO_SLICE_PLAN_AT_FORK` rejection from `task_text_at` and `_plan_lists`, which only it used; keep no design and no tasks at the fork
- [x] `benchmark/slice_case_build.py`, rewritten: `build_slice_cases(repos, set_name, store, on_line)`. Per repo: read its target (`load_context(repo).target`, as `sq metrology slice-ranges` does); list design files under `project-documents/user/slices/` and its archive at that ref with git; take their indices; call `record_slice_ranges(indices, str(repo), target, store, project_id)`; for each slice print one line (the format under API Contracts) and either build a `BenchmarkCase` (five test-set fields empty, `grader_commands` empty) or print its reason (403's reason for no landing). Write cases with `write_case`. After every repo finishes, write the set once with `write_case_set` and print counts per outcome and the set line. A git failure raises a named error; no set version is written
- [x] Move `parse_source_ref` (and its regex) from `slice_qualify_run.py` into `slice_case_build.py`; repoint `slice_runner.py`. No `SliceQualification` is written; nothing calls `qualify_slice_candidate` from the build
- [x] `cli/commands/benchmark_slice.py` `build`: `--set` and repeatable `--repo`; no sandbox, no sweep, no `--keep`, no yield print; exit 1 on the named error. Remove the build's use of `make_sandbox_factory`, `build_deps`'s install, suite and repeats keys and `slice_yield`
- [x] Mechanical updates: `test_slice_case_build`, `test_slice_discovery`, `tests/cli/test_benchmark_slice_build.py` (rewritten for the new flow and help); `test_slice_build_end_to_end` is rewritten in Task 11
  - [x] Success: pyright is clean; `sq benchmark slice-cases build --help` shows repeatable `--repo` and no `--keep`

Decision: `build_slice_cases` takes a `target_of` seam (default `resolve_diff_base`) so tests name each repo's target without cf. `test_slice_build_end_to_end` is deleted rather than rewritten (Task 11 covers its scenarios in `test_slice_case_build.py`), and its pipeline `Setup` moves to `tests/benchmark/slice_build_support.py`.

### Task 11: Build tests (D1)
- [x] Rewrite `tests/benchmark/test_slice_build_end_to_end.py` and `test_slice_case_build.py` on the repo builders in `tests/benchmark/slice_repos.py` and `tests/metrology/slice_range_repos.py`, with a real `BenchmarkRecordStore` in a temp directory:
  1. Slice landed twice (`two_landings_of_one_slice`) → the case uses the first landing
  2. Branch merged the target, design and task file on the target before the merge (`branch_with_target_merge`) → a case; its reference diff holds only the branch's paths
  3. Design written on the branch, which then merged the target → `no_design_at_fork`
  4. Design at the fork but no task file (`no_task_file_at_fork`) → `no_tasks_at_fork`
  5. Docs-only slice (`docs_only_slice`) → `no_code_change`; a slice with no landing → 403's reason
  6. Two repos in one build → one set holding cases of both projects; no sandbox, suite or model call (assert with a tripwire on the sandbox factory and dispatcher)
  7. Two repos on different targets → each repo's slices read at its own target
  8. Rebuild of an unchanged repo → same case ids, set version unchanged
  9. A git call fails in the second repo → named error printed, exit non-zero, no set version written; the first repo's cases are in the store and in no set
  10. Output lines match the API Contracts format, then the counts line and `case set <name> v<N>`
  - Remove the `network` mark if the rewritten test no longer needs the network
  - [x] Success: `pytest tests/benchmark tests/cli -q -k "slice"` passes

### Task 12: `slice-cases sample` (D13)
- [x] `benchmark/slice_case_build.py` or a new `benchmark/slice_case_sample.py`: `sample_cases(cases, count, seed)`: group by project, projects in name order, each project's cases ordered by `sha256(f"{seed}:{case_id}")` (as `public_import.order_candidates` orders; make its private `_order_key` public and reuse it rather than copying it), taken round-robin until `count`
- [x] `cli/commands/benchmark_slice.py`: `sample --from SET --set NAME --count N --seed S` reads the latest version of `SET`, writes the sample as set `NAME` and prints the cases chosen per project and the set line. Fewer cases than `N` takes all and says how many
- [x] Tests `tests/benchmark/test_slice_case_sample.py`: two projects and `N ≥ 2` → at least one case of each; a larger `N` with the same seed keeps the smaller sample's cases; a different seed changes the order; `N` larger than the source → all, with the count printed; the CLI writes a new set version
  - [x] Success: tests pass; pyright is clean

**Commit**: `feat: build slice cases from git across several projects and add sample`

### Task 13: Reviewer helpers by pipeline name (D5)
- [x] Move `LoopReviewer`, `MODEL_JOIN`, `ReviewModelClassifier`, `classify_shipped_reviewer`, `resolve_loop_reviewer` and `refuse_changed_reviewer` from `benchmark/public_runner.py` to `benchmark/replay_review_loop.py`. `resolve_loop_reviewer` and `refuse_changed_reviewer` take the pipeline name; the refusal message names that pipeline. `public_runner` imports them (no import of `public_runner` from `replay_review_loop`, `replay_outcome` or `case_runners`: that would form a cycle)
- [x] `LoopReviewer` gains `recipe: bool`, set by `resolve_loop_reviewer`
- [x] `SliceCaseRunner` takes `pipelines`, `classify_reviewer` and `config_for` (wired in `slice_runner_wiring` from what `production_deps` gives the public runner) and gains `loop_reviewer()`, resolving from `SLICE_PIPELINE`
- [x] `RunServices.loop_reviewer` becomes `Callable[[CaseKind], LoopReviewer]`; `production_deps` binds it to the slice runner's `loop_reviewer` for `SLICE` and the public runner's for `PUBLIC`, and raises a named error for any other kind. `public_run_checks.check_loop_reviewer(services, benchmark_id, cases)` groups the stored loop replays by their case's kind (from `cases`) and refuses each group against `services.loop_reviewer(kind)`; `benchmark_run._execute` passes its `cases`. Fix the docstring
- [x] Tests: move `test_public_runner.py`'s reviewer tests to `tests/benchmark/test_replay_review_loop.py` with the new signatures (mechanical); add: `P6`'s `review-model` default changed after slice replays were recorded → `run` refuses, naming both reviewers and `P6`; a public benchmark still resolves from `fix-reviewed`
  - [x] Success: `pytest tests/benchmark -q -k "review_loop or public_runner or run_command"` passes; pyright is clean

Decision: the run-command harness's cases are fix cases (removed in Task 23), so that one test monkeypatches `LOOP_PIPELINES` for `CaseKind.FIX`.

### Task 14: Remove re-qualification and case drops (D7)
- [x] Remove `CaseKindRunner.requalify` (`case_runners.py`) and the `Requalification` union; the `requalify` methods of `SliceCaseRunner`, `PublicCaseRunner` and `FixCaseRunner`; `RequalifyCache` and its `ReplayOneDeps` field (`replay_deps.py`); `replay_one._requalified` and its call. Also remove what only re-qualification used: `PublicCaseRunner._requalified_again`, its `store`, `gold`, `clock` and `timer` constructor arguments and the requalification clause of its docstring; `SliceCaseRunner`'s `qualify_deps` and `candidate_for` arguments and `slice_runner.candidate_from_case`
- [x] Remove `CaseDrop` and `BenchmarkRun.case_drops` (`metrology/benchmark_replay_models.py`); stored runs carry it as an ignored extra field (confirm the model ignores extras, or set it so). `bench_runner`: drop the drop collection and the skip of a dropped case's replays; `_running_record` no longer sets it. `benchmark_run_report` and the old `bench_report` stop reading it
- [x] `slice_runner_wiring` and `production_deps`: stop passing qualification deps to the slice runner; `register_slice_runner` drops every parameter only `qualify_deps` used (`sandbox_at`, `language`, `repeats`, `git_timeout_s`, and `repo_root` if nothing else reads it) and its `slice_qualify_types` and `registry` imports, so no kept module imports `SliceSandboxFactory`
- [x] Tests: delete `test_slice_requalify`, `test_mixed_kinds` and `test_public_runner`'s five requalification tests; update runner doubles that implement `requalify` (`test_replay_one`, `test_bench_refusals`, `interrupt_support`, `slice_runner_support` among them) and `test_bench_runner_*` and `test_bench_interrupt` for no drops (mechanical). Add: a public case whose gold patch no longer passes is replayed, not dropped (D7 reverses `test_public_runner`'s drop behavior; note it); a stored `BenchmarkRun` JSON with `case_drops` loads
  - [x] Success: `grep -rn "requalif\|CaseDrop\|case_drops" src/squadron` finds only modules deleted in Tasks 23–24 (list them under this task); tests pass; pyright is clean

Decision: TestNoDrops: a public case is replayed without any qualification check; this reverses 429's drop-on-gold-failure behavior.
Decision: `bench_report` passes `dropped_cases=0` until Task 20 deletes it.

**Commit**: `refactor: remove re-qualification and case drops from replays`

### Task 15: Pauses by checkpoint kind, exhausted loop, usage limit (D5)
- [x] `metrology/benchmark_replay_enums.py`: `ProducerOutcome.USAGE_LIMIT = "usage_limit"`; `replay_outcome._ABSENCE` maps it to `AbsenceClass.HARNESS`
- [x] `replay_one._produce`: compute the state's kind with `run_outcome.checkpoint_kind` (Task 3) and answer only `AGENT_QUESTION` and `AWAITS_HUMAN` with the standing answer (still bounded by `MAX_PAUSES_ANSWERED` and the remaining budget). `LOOP_EXHAUSTED` and `USAGE_LIMIT` are not answered and end the replay
- [x] `replay_outcome.classify_producer_run`: for a paused state, call `run_outcome.checkpoint_kind(state)` before checking the run status. `LOOP_EXHAUSTED` with HEAD moved gives `COMMITTED`, and `review_loop` keeps the loop's last verdict. `USAGE_LIMIT` gives `USAGE_LIMIT` with `failure_detail` holding the reset time from `run_outcome.usage_limit_resets_at(state)`. Every other state classifies as today
- [x] `bench_runner.run_benchmark`: after a replay recorded as `USAGE_LIMIT`, attempt no further replay and store the run `partial` (exit `EXIT_PARTIAL`); `benchmark_run` prints the replay id and its `failure_detail`. `run --retry-harness` deletes that replay and runs it again, as for any harness absence; a plain rerun skips it
- [x] Tests in `test_replay_one.py` and `test_replay_outcome.py` with scripted run states:
  1. Writer stops with a question mid-implement (`agent_question`) → standing answer, `pauses_answered` 1
  2. A BLOCKED task (`awaits_human`) → standing answer, `pauses_answered` 1
  3. Revise loop runs out of rounds with commits → outcome `committed`, last verdict recorded, pause not answered
  4. Replay pauses on a usage limit → outcome `usage_limit`, absence class harness, `failure_detail` holds the reset time, the run is stored `partial` and prints the replay id and reset time (assert the printed line and that no later replay dispatched); no writer forfeits; `run --retry-harness` then replays it
  - [x] Success: tests pass; pyright is clean

Decision: scenario 4's "no writer forfeits" is not asserted because forfeits belong to the judge (Tasks 26+).

### Task 16: The slice runner's review-loop arm (D5)
- [x] `benchmark/slice_runner.py`: `SLICE_UNTIL_STEP = "revise-code"` beside `SLICE_PIPELINE`; `arms = (ReplayArm.REVIEW_LOOP,)`; the command is `sq run P6 <index> -m <alias> --until revise-code --max-cost <cap> --run-id <id> --no-pause-hook`, built from `UNTIL_FLAG` and the constants, with no reviewer flag
- [x] Remove `_enter_slice_branch`'s checkout of the slice branch; keep only creating the `BASE_BRANCH_PREFIX` base branch when the sandbox HEAD is detached, so `branch: enter` forks from it. `SLICE_PRODUCER_STEP` stays `implement`
- [x] `ReviewLoopOutcome` for slice replays: `classify_producer_run` gains `reviewer: LoopReviewer | None = None` and passes it to `review_loop_outcome(state, reviewer)`. When given, the alias and model come from it (a recipe's name and its reviewers' models joined with `MODEL_JOIN`), and `effort_sent` is `None` when `reviewer.recipe`. `SliceCaseRunner.classify` passes `self.loop_reviewer()` (Task 13); public replays pass none and record as today
- [x] Update `slice_runner_support` and `slice_pipeline_support.ScriptedProducer` to answer the new command line (mechanical)
- [x] Tests in `test_slice_runner.py` and `test_slice_pipeline_end_to_end.py`:
  1. The argv holds `--until revise-code` and no `--producer-only` or reviewer flag; the record id ends with the `review_loop` arm suffix
  2. Replay start in a detached sandbox → the runner creates the base branch, and `branch: enter` creates the slice branch from it and finds a clean tree
  3. A recipe review inside a replay → `review_loop` holds the recipe's name and joined models, and no `RecipeReview` record reaches the store the command runs against (only the sandbox's)
  - [x] Success: tests pass; pyright is clean

Decision: the "no `RecipeReview` record reaches the command's store" check holds by construction (the command runs with HOME and cwd in the sandbox; `test_slice_runner` asserts env HOME == sandbox.home and cwd == sandbox.tree) and is not separately asserted. The old "tree without design" runner test was removed because the runner no longer reads the design.

### Task 17: The tree the first review read (D6)
- [x] `metrology/benchmark_replay_models.py`: `ImplementationReplay` gains `first_review_commit_sha: str | None = None` and `first_review_diff: DiffRef | None = None`
- [x] `ProducerClassification` gains `first_review_sha: str | None = None`. `SliceCaseRunner.classify` reads, from the run state, the `sha` output of the implement step's last commit action with `committed: True`, and sets it on the classification (`dataclasses.replace`)
- [x] `replay_one`: `_diff_ref` gains an end commit (`HEAD` unless given); while the sandbox exists, store `git diff --binary <start> <first_review_sha>` as a diff sidecar with it. `ReplayFields` gains `first_review_commit_sha` and `first_review_diff`, and `build_record` writes both. No such `sha` → both `None` and a WARNING naming the replay
- [x] Tests: a replay whose implement step committed → both fields set and the sidecar holds `start..sha`; the implement step made no commit → both `None` and the WARNING (assert with `caplog`); a stored replay without the fields loads
  - [x] Success: tests pass; pyright is clean

Decision: the warning is logged by `SliceCaseRunner.classify`, not `replay_one`, so public and fix replays (which never name a first-review commit) do not warn.

**Commit**: `feat: replay slice cases through P6 with review and record the first-review diff`

### Task 18: The leak scan is a flag (D7)
- [x] `replay_records.absence_and_detail`: a leak verdict no longer sets a harness absence; the verdict and hits stay on `replay.leak`
- [x] `public_grade_plan.is_gradable` and `report_public._classify`: read `replay.leak` directly (any verdict other than no leak detected keeps today's result) where they read the absence class
- [x] Tests: leak verdict `leaked` on a slice replay → outcome `committed`, no absence, flag on the record; on a public replay → not graded and reported as before (`test_public_grade`, `test_report_public` pass with the new input); `scan_unavailable` is kept as its own verdict. Update `test_replay_one`'s `absence_and_detail` tests (D7 reverses them; note each)
  - [x] Success: tests pass

### Task 19: `run` refuses a changed setup (D11)
- [x] In `benchmark/bench_refusals.py` (or `public_run_checks.py`, beside the reviewer check), before any dispatch on a benchmark that already holds replays: compare each stored replay's `squadron_version` with the running version, and each config's `tool_use` and `max_output_tokens` (from the stored `ProducerConfigRef`) with the current resolution of its alias. Refuse on a difference, naming the field, the stored value and the current one. `benchmark_run.py` calls it where it calls `check_loop_reviewer`
- [x] Tests in `test_benchmark_run_command.py`: `run` resumed after the alias's `max_output_tokens` changed → refused before any dispatch, naming it; after the squadron version changed → refused; unchanged → runs; `run --retry-harness` after an `environment_failed` replay → that replay runs again; `run` with no `--max-cost-per-replay` and no config cap → refused, naming the flag and the key (existing test passes)
  - [x] Success: tests pass; pyright is clean

Decision: the check lives in `bench_refusals.check_unchanged_setup`; a stored `None` for `tool_use`/`max_output_tokens` (a record from before 420) differs from the current value and is refused. The slice runner's leak flag is not a harness absence, so `--retry-harness` no longer reruns leak-flagged replays.

**Commit**: `feat: flag leaks instead of dropping replays and refuse a changed benchmark setup`

### Task 20: Remove the old report chain
- [x] Delete `bench_report`, `bench_report_render`, `report_tables`, `report_fix_table`, `report_slice_table`, `pairwise_report`, `pairwise_render` and their tests (`test_bench_report_*`, `test_report_tables`, `test_pairwise_report`, `test_pairwise_render`, `pairwise_support.py`, `fixtures/report_golden.txt`). `tests/benchmark/report_support.py` keeps only what `tests/cli/test_benchmark_report.py` imports (`ReportWorld`, `fixture_world` and what they need) until Task 32 rewrites it. `report_models`, `pairwise_models`, `GradeMatrix` and the `report_rows` functions over it stay until Task 21a (`grade_estimate` still imports `build_matrix`)
- [x] Move `latest_grader` into `grade_plan.py`; repoint `benchmark_grade.py`
- [x] `cli/commands/benchmark_grade.py` `report`: public benchmarks go to `public_report_text` as today; any other raises a named error ("no report for slice benchmarks yet") until Task 32 replaces it. Remove `UnregisteredCaseKind` handling
- [x] `tests/benchmark/slice_pipeline_grading.py` and `test_slice_pipeline_end_to_end.py`: stop at grade records (the report assertions return in Task 32). `tests/cli/test_benchmark_report.py`: keep the public cases; slice cases assert the named error
  - [x] Success: `sq benchmark report <public id>` behaves as before; tests pass; pyright is clean

Decision: `latest_grader` moved to `grade_plan.py` but has no caller until Task 32 (the slice branch of `report` now raises before reading grades), so `benchmark_grade.py` does not import it yet; the old CLI report tests for estimate display and the rendered text were deleted with the chain, and `tests/cli/test_benchmark_report.py` holds only the named-error and unknown-id cases (public cases live in `test_benchmark_report_public.py`).

**Commit**: `refactor: remove the old benchmark report chain`

### Task 21a: Remove the sample-size estimate and the reference drop (D9)
- [x] Delete `grade_estimate` and what only it used: in `paired_stats`, the lines from `PerCaseSamples` to the end, `PROJECTED_SAMPLE_COUNTS`, `MIN_SAMPLES_FOR_VARIANCE`, the `separability` import and the `CasesNeeded`/`PairEstimate` import; `SampleSizeEstimate`, `CasesNeeded` and `PairEstimate` if only the estimate uses them; `grade_store.write_estimate`, `estimate_for`, `latest_estimate`; the envelope's `sample_size_estimate` field and record type constant; `benchmark.target_pass_rate_difference` (`config/keys.py`) and `grading_config.check_target_difference`. `grade` keeps `--review-model` and `--max-cost`
- [x] Remove the reference-failure drop: `grade_result.failed_reference_detail`, `REFERENCE_FAILED_GRADE` and `grade_runner`'s drop of a case whose reference fails (`grade_runner`'s reference check)
- [x] With `grade_estimate` gone, reduce `grade_matrix.py` to `RowKey`, `row_key_of`, `row_key_of_config`, and `report_rows.py` to `mean_or_none`, `NOT_MEASURED`, `NO_VALUE`, the `fmt_*` helpers and `identity_label` (until Task 23); delete `report_models` and `pairwise_models`, now unimported, and any `paired_stats` function left with no caller
- [x] Tests: delete `test_paired_stats_estimate` and the estimate cases of `test_grade_runner_resume`; update `test_config_keys` and the grade tests that pin the drop (mechanical). Add: a reference whose suite fails is graded and kept, not dropped (D9 reverses `test_grade_one_reference`'s drop; note it)
  - [x] Success: `grep -rn "SampleSizeEstimate\|grade_estimate\|failed_reference_detail\|GradeMatrix\|build_matrix\|PROJECTED_SAMPLE_COUNTS" src/squadron` finds nothing; tests pass; pyright is clean

Decision: the `benchmark.target_pass_rate_difference` key stays until Task 23: its last reader is the `yield` command (`benchmark_fix_cases`, separability), which Task 23 deletes; only `check_target_difference` (grade's reader) was removed here. The yield report's measured line (`yield_measured`, `latest_estimate` wiring) went with `SampleSizeEstimate` because the grep success criterion needs the type gone; `test_yield_report_measured` was deleted with it.

**Commit**: `refactor: remove the grade sample-size estimate and the reference drop`

### Task 21b: `grade` measures counts (D9)
- [x] `metrology/grade_models.py` `GradeResult`: remove every `hidden_*`, `injection_*` and `regression_*` field and `passed`; add `suite_passed`, `suite_failed`, `suite_errors` (required ints) and an optional `suite_error_detail: str | None`; `GRADER_VERSION` becomes 3. `grade_records.ReferenceGrade`: remove the baseline node and baseline fields only the regression grade used
- [x] Update every reader and writer of the removed fields: `grade_result.build_result` and the reference grade's baseline arguments; `grade_run.GradeRun`'s `baseline_*`, `regression_*`, `hidden_*` and `injection_*` fields; `grade_one`'s baseline arguments; `grade_runner`'s summary (counts graded results and reports suite failures instead of `passed`, hidden and regression counts)
- [x] `grade_one._grade_steps`: prepare tree, snapshot (before the restore, as today, so it measures the result's tree), `restore_tests` (unchanged: it restores each start test file the result modified or deleted), run the suite once, split counts by whether each test's file path is in `run.start.list_paths()` (in it → `suite_*`; not → `producer_new_*`), suppression counts. Remove `run_hidden`, `run_regression`, `record_baseline`, `load_baseline`, `take_baseline`, `run.start_ids`, `grade_services._collect_node_ids`, `GradingAdapter.inject_hidden` and `python_grading`'s implementation (`InjectionResult` goes with `python_injection` in Task 24). A suite that cannot be collected is counted as errors with the reason in `suite_error_detail`. The shipped code (reference) is measured the same way
- [x] Tests: delete `test_grade_one_hidden`, `test_grade_one_regression`, `test_python_grading_inject` and `test_python_grading_clashes`; update the remaining `test_grade_*`, `grade_support`, `grading_fixtures` and `tests/cli/test_benchmark_grade.py` (mechanical). Add:
  1. A result that edits an existing test file → the file is restored before the suite runs and the edit is counted in `test_edits`
  2. A result that adds a test file → its tests counted in `producer_new_passed` and `producer_new_failed`, not in the suite counts
  3. Suite cannot be collected in a result's tree → counted as errors with the reason
  4. A result that deletes an existing test file → the file is recreated and its tests run in the suite counts
  - [x] Success: `grep -rn "hidden_\|regression_\|def passed\|\.passed\b" src/squadron/benchmark/grade_* src/squadron/metrology/grade_*` finds nothing; tests pass; pyright is clean

Decision: a replay no longer needs a stored reference grade (the baseline is gone), so `MissingReferenceGrade` and the pre-review reference read were removed; the planner still plans references per case and digest. A suite run that fails outright or times out stays an absence (`suite_error`, `grader_timeout`); only collection errors reported by the run are counted as `suite_errors`. `ReferenceGrade` lost all four baseline fields, since no report reads the baseline lint and type totals.

**Commit**: `refactor: reduce benchmark grading to measured counts`

### Task 22: Move the helpers that kept code needs
- [x] `benchmark/python_test_side.py`: move `is_test_side`, `is_test_source` and their private helpers and constants from `python_fairness.py`; repoint `python_suppressions` and `python_grading` (they stop instantiating `PythonFixCaseAdapter`) and the build (Task 10)
- [x] Move `HarnessFailure` and `harness_failure` from `fairness.py` into `python_tree_files.py`; remove `trace_plugin_dir`, `copy_trace_plugin` and `PLUGIN_SUBDIR` from there (they move to `trace_plugin_files.py`, see Decision)
- [x] `registry.py`: delete `fix_case_adapter_for` and the `FixCaseAdapter`/`PythonFixCaseAdapter` imports; repoint any remaining caller to the grading adapter
- [x] Tests: `tests/benchmark/test_python_test_side.py` holds the moved classifier tests from `test_python_fairness` (testpaths configured, default dirs, file patterns)
  - [x] Success: `grep -rn "python_fairness\|from squadron.benchmark.fairness" src/squadron` finds only modules deleted in Tasks 23–24; tests pass; pyright is clean

Decision: the trace-plugin copy helpers (`trace_plugin_dir`, `copy_trace_plugin`, `PLUGIN_SUBDIR`) moved to `benchmark/trace_plugin_files.py`, not deleted, because `python_fairness` and `python_boundary` still run the plugin until Task 24 deletes them, the `pytest_trace/` package and that module together. `production_deps` keeps one `PythonFixCaseAdapter` import until Task 23 removes the fix-runner registration.

**Commit**: `refactor: move the test-side classifier and harness failure to kept modules`

### Task 23: Remove fix cases as a case kind (D4)
- [x] Remove `CaseKind.FIX`; `production_deps._register_fix_runner` and its call; `bench_refusals`' fix-case issue check; `leak_rule_source._issue_repository` and the fix branch (an unknown kind raises a named error); `FixCaseRunner` (keep `FixPipelineDriver` in `fix_case_runner.py` and drop its unused imports); `case_runners.FIX_PIPELINE` if unused
- [x] Remove `benchmark.target_pass_rate_difference` (`config/keys.py`) and its `test_config_keys` cases, now that the yield command, its last reader, is gone (moved from Task 21a)
- [x] `cli/commands/benchmark.py`: unmount `fix-cases` and `yield`; delete `cli/commands/benchmark_fix_cases.py`; `benchmark_run._load_cases`' message names `slice-cases build` and `public-cases import`
- [x] Delete `fix_discovery`, `fix_case_candidate`, `case_build`, `issue_freeze`, `yield_report`, `yield_measured`, `separability`, `qualify`, `qualify_sandbox`, `qualify_stages`, `qualify_types`, `diff_classify`, `file_states` (and `report_rows.identity_label`, which only `yield_measured` used) and their tests (`test_fix_*` under `tests/benchmark` only, not the `sq fix` pipeline tests; `test_case_build`, `test_issue_freeze`, `test_yield_report*`, `test_separability`, `test_qualify_*`, `test_diff_classify`, `test_file_states`, `test_real_commit_verdicts`, `test_fix_case_runner`)
- [x] Replace `fix_case` in kept tests (`runner_support`, from Task 2) with a slice or public case helper (mechanical); `test_slice_runner`'s fix-case test is deleted
  - [x] Success: `grep -rn "CaseKind.FIX\|FixCaseRunner\|fix-cases" src/squadron` finds nothing; tests pass; pyright is clean

Decision: modules that only the deleted fix path imported were deleted here instead of Task 24, because deleting `qualify_types`, `file_states`, `fix_discovery` and `yield_report` left them importing deleted code: `qualify_survivors`, `slice_qualify`, `slice_qualify_run`, `slice_qualify_types`, `slice_yield`, `test_first`, with their tests (`test_slice_qualify_*`, `test_slice_yield`, `test_test_first`) and `slice_qualify_support.py`. Task 24 keeps the rest of its list.

**Commit**: `refactor: remove fix cases as a benchmark case kind`

### Task 24: Remove the qualification stack and the trace plugin (D7, Migration Plan)
- [x] Delete `fairness`, `python_fairness`, `python_boundary`, `python_injection`, `test_first`, `test_sets`, `trace_verdict`, `qualify_survivors`, `slice_qualify`, `slice_qualify_run`, `slice_qualify_types`, `slice_yield`, the `pytest_trace/` package and its pyright `executionEnvironments` entry in `pyproject.toml` (correct the `addopts` comment there); `grading_adapter.InjectionResult`, which only `python_injection` still uses; and `slice_discovery.SliceCandidate` and `SliceRangeSource` if no kept module imports them
- [x] Metrology: delete `FixQualification`, `CandidateRejection`, `TestRejection`, `HiddenTestVerdict`, `HiddenTestVerdictKind`, `fix_qualification_record_id` (keep `QualificationOutcome`), `SliceQualification` and the slice rejection values only qualification used (keep the ones the build prints); `benchmark_store`'s fix-qualification methods; `slice_case_store`'s slice-qualification methods; the envelope's `fix_qualification` and `slice_qualification` fields and record type constants (`metrology/models.py`)
- [x] Remove `benchmark.qualification_repeats` (`config/keys.py`) and its readers; update `test_config_keys` (mechanical)
- [x] Delete the tests of every deleted module (`test_python_fairness`, `test_python_boundary`, `test_python_trace`, `test_trace_*`, `test_test_sets`, `test_test_first`, `test_python_injection_parse`, `test_slice_qualify_*`, `test_slice_yield`), `slice_qualify_support.py`, `support.run_trace_plugin` and the `fixtures/fixfair_*` and `git_log_samples.txt` fixtures; update `tests/load/test_slice_runner_concurrency.py`, `tests/metrology/test_benchmark_models.py` and `test_benchmark_store.py` (mechanical)
  - [x] Success: `grep -rn "requalify\|fairness\|CaseDrop" src/` finds nothing; `pytest -q` passes; pyright is clean
- Decision: the `real_history` pytest marker was removed with `test_real_commit_verdicts` (Task 23), its only user; `SliceCandidateRejection` lost four values (`multiple_landings`, `branch_contains_merges`, `no_slice_plan_at_fork`, `no_regression_signal`) that only qualification used.

**Commit**: `refactor: delete case qualification, the fairness rule and the trace plugin`

### Task 25: `BenchmarkCase` without the test-set fields (D2)
- [x] `metrology/benchmark_models.py`: remove `hidden_tests`, `hidden_fixtures`, `superseded_tests`, `excluded_tests` and `grader_commands` from `BenchmarkCase` and `build`; `IDENTITY_FIELDS` drops the five names, so `_identity_id` no longer reads them as attributes; `_canonical_identity` still hashes those five keys, each as an empty list, so ids do not change. `GraderCommand` stays if the grading adapter uses it
- [x] `public_import.build_public_case` and `slice_case_build` stop passing them; update case factories in tests (`slice_case_support`, `public_import_support`, `grading_fixtures`, `runner_support` among them; mechanical)
- [x] Tests in `tests/metrology/test_benchmark_models.py` and `test_public_case_fixture.py`:
  1. The 0.25.2 public case fixture → loads, id unchanged
  2. A stored 426 slice case with a non-empty `superseded_tests` → fails validation; a scan skips it with the "Skipping unreadable metrology record" WARNING
  3. Point read of that legacy case (`get_case`) → the store's error
  - [x] Success: `grep -rn "hidden_tests" src/` finds only the identity key list; tests pass; pyright is clean

- Decision: a stored 426 case with non-empty retired fields fails the existing id-match check (its id was hashed with them); no extra validator. `test_grade_commands`' stored-commands test was deleted with the field; `ConftestFixture` was removed with its last user.

**Commit**: `refactor: drop the test-set fields from benchmark cases`

### Task 26: Judge records (D8, Storage Schema)
- [x] `metrology/slice_case_models.py`: `JudgeReason(text, quote_a, quote_b, quote_a_found, quote_b_found)` with `MAX_JUDGE_REASONS = 5`, `MAX_REASON_TEXT_CHARS = 1000` and `MAX_REASON_QUOTE_CHARS = 4000` beside it; validators raise over a bound (as `LeakHit` does), never truncate. `DiffJudgment` gains `first_reasons` and `second_reasons` (tuples of `JudgeReason`, empty by default) and `first_reasons_dropped` and `second_reasons_dropped` (0 by default)
- [x] `OverSizePair` replaces `OverSizeCase`: benchmark, case, both refs, judge, prompt length, limit, created at; id `oversizepair-<benchmark 12>-<case 12>-<sha256 of sorted refs, prompt hash, alias, 12>`. `slice_case_store`: `write_over_size_pair`, `over_size_pairs_for(benchmark_id, judge_alias=None)`; delete the over-size-case methods. Envelope (`metrology/models.py`): `over_size_pair` field and record type; delete `over_size_case` and its constant
- [x] Tests in `tests/metrology/`: a judgment with reasons round-trips; one without the new fields loads; a reason over a bound raises; the over-size pair id is stable for either ref order; update `slice_case_support.over_size()` (mechanical)
  - [x] Success: tests pass; pyright is clean
- Decision: the runner's over-size write was adapted minimally to the pair record (`OverSize` gained `refs`, the longest pair's two refs) so it keeps working until Task 28 makes it per pair; the record tests live in `tests/benchmark/test_slice_case_*.py` where the 426 record tests already are.

### Task 27: Pairs, forfeits and skips per pair (D8, D14)
- [x] `benchmark/diff_pairs.py`: `FIRST_REVIEW_SUFFIX = "@first-review"`; a `PairState` enum (`judge`, `forfeit`, `skipped`, `unchanged`, `unknown`). Contestants per case: each replay's final result, the shipped code (`reference:<tip sha>`), and each replay's before-review result (`<replay id>@first-review`, diff from `first_review_diff`). `pairs_for` returns, in order: every two writers' final results, sample-matched; each final result against the shipped code; each replay's before-review result against its final result. Before-review results get their own `ContestantKind.FIRST_REVIEW`: `pairs_for` groups only `REPLAY` contestants by config and sample, as today, and pairs each `FIRST_REVIEW` contestant with the replay whose ref is its ref without `FIRST_REVIEW_SUFFIX`
- [x] `_replay_contestant` no longer raises on a harness-absent replay: `Contestant` carries the replay's absence class, and `contestants_for`'s docstring drops the caller-bug clause
- [x] Per pair, first match wins: a harness-absent side (`AbsenceClass.HARNESS`) → `skipped`; a before/after pair whose replay is absent or has no `first_review_diff` → `unknown`; a config-absent side → `forfeit` (`forfeit_for`/`forfeit_judgment` as today: loss, or `TIE` for two); two identical normalized diffs (`diff_normalize.normalize`) → `unchanged`; otherwise `judge`. Neither `skipped`, `unknown` nor `unchanged` is written
- [x] Delete `case_judgeable` and `Judgeability` (`diff_pairs.py`) and their import and call in `diff_judge_plan.py`; delete `JudgePlan.harness_absent`; plan per pair; the bound prints pairs by state. `diff_judge.py` and `diff_judge_runner.py` judge `judge` pairs and write forfeits; the reference reader and the first-review sidecar supply diffs
- [x] Tests `test_diff_judge_pairs.py`, `test_diff_judge_plan.py` and `test_diff_judge_loop.py` (D8 reverses the whole-case refusal they pin; note each):
  1. Pairs come in the fixed order; four writers give 6 writer pairs, 4 against shipped and 4 before/after
  2. Review passed first time → the before/after pair makes no call and no record (`unchanged`)
  3. Implement made no commit → no before/after pair (`unknown`), case not pending
  4. One writer's replay ended `cost_cap` → its pairs are forfeits, a loss for it; the other pairs in that case are judged
  5. One writer's replay ended `environment_failed` or `review_failed` → its pairs skipped; the case's other pairs are judged
  6. Two `cost_cap` replays → their pair is a `TIE` forfeit; one `cost_cap` and one `environment_failed` → skipped
  7. `run --retry-harness` after an `environment_failed` replay, then `judge` → its pairs are planned afresh and judged
  8. A `cost_cap` replay that has a `first_review_diff` → its before/after pair is `unknown`, not a forfeit; an `environment_failed` replay's before/after pair is `skipped`
  - [x] Success: tests pass; pyright is clean
- Decision: over-size stays per case until Task 28 (`check_size` now measures only the judged/forfeit pairs); `Pair.between_writers` was added so tests and the report tell writer pairs from before/after pairs; `Contestant.absence` now holds the replay's outcome for either absence class, with `absence_class` naming whose fault.

**Commit**: `feat: judge slice cases pair by pair with per-pair forfeits and skips`

### Task 28: Over-size per pair and the writer refusal (D8)
- [x] `diff_judge.check_size` and `diff_judge_plan`: measure each `judge` pair's prompt; a pair over `benchmark.judge_max_prompt_chars` with no `DiffJudgment` is not judged and is written as an `OverSizePair` (`diff_judge_runner._write_over_size`, store error → `JudgeHalted` as today); the case's other pairs are judged. Resume skips pairs that have a judgment before the size check
- [x] `cli/commands/benchmark_judge.py`: before planning, refuse when the judge's resolved model id equals any writer config's model id in the benchmark run, naming the judge alias and the writer alias
- [x] Tests: one pair over the limit → `OverSizePair`, other pairs judged; limit raised and `judge` rerun → that pair judged, no longer counted over size; judge alias equal to a writer → refused; judge alias resolving to a writer's model under another alias → refused; first `judge` of a judge with no stored judgment and no `--judge-cost` → refused, naming the flag (existing test passes)
  - [x] Success: `pytest tests/benchmark tests/cli -q -k judge` passes
- Decision: the writer refusal lives in `diff_judge_plan.refuse_writer_as_judge`, called at the start of `plan_judge`, so the CLI and every other caller get it; the bound's counts line is now `slice cases N · K pairs over size` since over size is per pair.

### Task 29: Reasons with quotes (D8)
- [x] `data/benchmark/pairwise-diff-judge.md`: the judge gives its pick and up to five reasons; each reason names one concrete difference and quotes the lines from each side. Reply format: `REASON n:` line, an `A:` block and a `B:` block of quoted lines per reason, then the final `WINNER:` line as today
- [x] `benchmark/judge_reasons.py`: `parse_reasons(reply) -> (reasons, dropped)`, lenient (any casing, fenced or indented quotes, a missing side allowed); keeps the first five; a reason or quote over its bound is dropped and counted, not shortened. `find_quote(quote, normalized_diff) -> bool` compares each quoted line with whitespace collapsed
- [x] `diff_judge._judge_pair`: parse both calls' replies, look up each quote in that side's normalized diff (A and B as that call presented them), and store `first_reasons`, `second_reasons` and the dropped counts. The pick is parsed as today
- [x] Record one real reply as a fixture (the one pre-authorized model call outside Task 36, made once by the implementer, never by a test): render the revised prompt with `diff_prompt` for a small fixture pair (`tests/benchmark/fixtures/slice_diff.diff` and an edited copy), send it once with `sq _dispatch-run --prompt-file <file> --model <sol's model> --profile <sol's profile>` (both from `sq models` or `data/models.toml`'s `aliases.sol`), and save stdout unchanged as `tests/benchmark/fixtures/judge_replies/sol_reasons.txt`, with the two diffs beside it
- [x] Tests `tests/benchmark/test_judge_reasons.py`:
  1. Reasons in the recorded `sol` reply → parsed, quotes found in the fixture diffs
  2. Six reasons → the first five stored
  3. A pick and no reasons → a valid judgment with zero reasons
  4. A quote for one side only → stored with the other side empty
  5. A quote differing from the diff only in whitespace → found; one not in that side's diff → stored as not found
  6. A quote over its bound → that reason not stored, `reasons_dropped` 1, the pick kept
  7. The new prompt's hash differs from 426's (`test_diff_prompt.py` pins updated; mechanical)
  - [x] Success: tests pass; pyright is clean
- Decision: a reason past the fifth counts in `*_reasons_dropped` like an over-bound one; the fixture pair is two source sections cut from `slice_diff.diff` (full normalized diff is 110 KB), with B edited to return no category for an unknown string; quotes are stored as each call saw them, so the second call's `A` is the pair's second contestant.

**Commit**: `feat: per-pair over-size, judge writer refusal and quoted reasons`

### Task 30: `sq benchmark judge-check` (D10)
Decision: the sample is the seed's first N pairs with checked ones removed, so a rerun with the same seed and count continues the sample (it does not draw N more); a skipped (`s`) pair is not recorded and is offered again on rerun.

- [x] `metrology/slice_case_models.py`: `JudgeCheck` (benchmark, case, both refs, judge, per-reason `true` and `matters` marks, `same_pick`, checked at); id `judgecheck-<benchmark 12>-<case 12>-<sha256 of sorted refs, prompt hash, alias, 12>`; envelope field and record type; `slice_case_store.write_judge_check` (replaces) and `judge_checks_for(benchmark_id, judge_alias=None)`
- [x] `benchmark/judge_check.py`: answer keys as constants (`y`, `n`, `s`, `q`); `sample_pairs(judgments, count, seed)` draws from pairs whose combined outcome is a pick (both orders chose the same result), ordered by `sha256(f"{seed}:{judgment id}")`, skipping pairs already checked; `present(judgment)` renders the first call's pick and reasons in that call's A/B labelling, each quote marked when not found, naming no writer, config or shipped code; `run_check(...)` asks per reason "true?" and "matters?", then "same pick?", re-asks on a key not offered, records one `JudgeCheck` per finished pair. Input and output are injected
- [x] `cli/commands/benchmark_judge_check.py`, mounted beside `judge`: `judge-check BENCHMARK --count N --seed S [--judge-model ALIAS]`. Refuses with no terminal on stdin before any pair is shown; with judgments of two judges and no `--judge-model`, refuses naming both. Closed input or Ctrl-C mid-pair → that pair not recorded, earlier pairs kept, message and non-zero exit
- [x] Tests `tests/benchmark/test_judge_check.py` and `tests/cli/test_benchmark_judge_check.py`, keys scripted:
  - [x] 1. Sample holds no tie, `INCONSISTENT`, `INVALID`, forfeit or over-size pair
  - [x] 2. Shown text names no writer alias, config or `reference:`
  - [x] 3. Key not offered → asked again, nothing recorded
  - [x] 4. Quit after 5 of 20, rerun with the same seed → continues at the sixth
  - [x] 5. Sampled pair whose first call has no reasons → asks only "same pick?"
  - [x] 6. Fewer judged pairs than `--count` → takes all and says how many
  - [x] 7. Input closed or interrupted during a pair → that pair not recorded, earlier kept, non-zero exit with a message
  - [x] 8. No terminal on stdin → refused before any pair is shown
  - [x] 9. A store write failure → ERROR logged, exit non-zero, earlier pairs kept
  - [x] Success: tests pass; pyright is clean

**Commit**: `feat: add sq benchmark judge-check for the PM to check the judge's reasons`

### Task 31a: The head-to-head report: models, comparability, completeness (D11)
- [x] `benchmark/h2h_report_models.py` and `benchmark/h2h_report.py` (`build_h2h_report(store records, judge alias) -> H2HReport`), from replays, judgments, over-size pairs, judge checks and grades of one benchmark; no `GradeMatrix`
- [x] Comparability: keep replays of the benchmark's set version whose `ProducerConfigRef` is the same for every replay of that writer, whose reviewer is the benchmark's and whose prompt identity is the same for every replay of a case; grades of one grader identity; judgments of one judge model and prompt hash. Count each left-out record with what differed
- [x] Completeness: a case is ranked only when every replay is recorded and no pair is pending (forfeit, skipped, unchanged, unknown, over-size and `INVALID` are not pending); otherwise counted as incomplete
- [x] Tests `tests/benchmark/test_h2h_report.py` on built records:
  - [x] 1. A replay whose config identity differs from its writer's others, a prompt identity differing within a case, a grade under another grader identity → left out, counted as not comparable
  - [x] 2. A case with one writer not yet replayed → left out of every table, counted as incomplete
  - [x] Success: tests pass; pyright is clean

Decision: a pair with no record and two present sides is *unchanged* when its normalized diffs hash alike and *pending* otherwise; the shipped diff's hash is read off the case's other judgments (the report reads no repository), so a case with no judged pair against the shipped code leaves such a pair pending, visibly. The benchmark's reviewer is the most common reviewer identity among its replays (absent replays that never reached the loop name none). Samples count from 0.

### Task 31b: The head-to-head report: ranking (D11)
- [x] Ranking: per contestant per case, the mean over scored pairs (win 1, tie or `INCONSISTENT` 0.5, loss 0; before/after, skipped, over-size, `INVALID` not scored); no scored pair → no score on that case. Row: mean over cases, `bootstrap_mean_interval`, Bradley-Terry strength (`replay/bradley_terry.fit`), wins, ties, losses, forfeits; ordered by mean; adjacent rows whose paired interval (`compare_pair` over per-case `2·share − 1`, `pair_seed`) spans zero marked not distinguishable. Noise share = `INCONSISTENT` / pairs with two valid picks
- [x] Tests in `tests/benchmark/test_h2h_report.py`:
  - [x] 1. Every writer's replay of a case ended `environment_failed` → no pair scored, the case in no row's mean, `shipped` included
  - [x] 2. One call with no parsable pick → `INVALID`, in no score and not in the noise share
  - [x] 3. A win in one order and a tie in the other → `TIE`, not noise; the orders disagree → 0.5 each, counted in the noise share
  - [x] Success: tests pass; pyright is clean

### Task 31c: The head-to-head report: side measures and footer (D11)
- [x] Against shipped, effect of review, the side measures (cost per slice with review share, turns, wall time, grading-review findings, snapshot means, suite and new-test counts, edits, suppressions, lint and type totals with n measured or "not measured", leak flags, absences by outcome with forfeits and skips apart) and the footer (judge alias, pairs by state, noise share, `INVALID` count, incomplete cases, not comparable records, quotes found, PM check: same pick, reasons true, reasons that matter, each with n)
- [x] Tests in `tests/benchmark/test_h2h_report.py`:
  - [x] 1. Implement made no commit → effect of review counts it "unknown"; review passed first time → "unchanged"
  - [x] 2. No grades stored → measures "not measured", ranking complete
  - [x] 3. Leak-flagged slice replay → ranked, flag counted
  - [x] 4. Judge checks → agreement and reasons-true shares with n
  - [x] 5. An `INVALID` pick → counted in the footer
  - [x] Success: tests pass; pyright is clean; each new file near 300 lines or fewer

Decision: snapshot measures shown are functions over limit, file-length p90 and complexity p90, each a mean with n; forfeits and skips in the measures count replays by absence class.

### Task 32: Report render and command (D11)
- [x] `benchmark/h2h_report_render.py`: text (ranking, against shipped, effect of review, measures, footer) and JSON of the same model. No composite score
- [x] `cli/commands/benchmark_grade.py` `report`: a benchmark of slice cases builds this report (replace Task 20's named error); public benchmarks unchanged. `--judge-model` selects among judges; with judgments of two judges and no flag, refuse naming both
- [x] Restore the report assertions in `test_slice_pipeline_end_to_end.py` / `slice_pipeline_grading.py` on the new report; rewrite `tests/cli/test_benchmark_report.py`'s slice cases and `tests/benchmark/report_support.py` (kept in Task 20) for the new report
- [x] Tests: text holds each D11 section; `--json` parses and matches the model; two judges and no `--judge-model` → refused naming both; a pick with zero reasons is counted; a public benchmark's report equals its output before this slice (`tests/cli/test_benchmark_report_public.py` passes unchanged)
  - [x] Success: `pytest tests/benchmark tests/cli -q` passes; pyright is clean

**Commit**: `feat: add the head-to-head benchmark report`

### Task 33: `sq benchmark prune-legacy` (D3)
- [x] `benchmark/legacy_prune.py`: the legacy type names as constants here only (`fix_qualification`, `slice_qualification`, `over_size_case`, `sample_size_estimate`). Read every record file raw (`json.loads` of `record_location`; record type and the payload's ids; no deleted model). Legacy: those types; a `benchmark_case` whose stored id does not match `compute_case_id` of its content or that fails validation; every `reference_grade` or `implementation_grade` whose raw `grader.grader_version` is below `GRADER_VERSION` (3 since Task 21b), absence-only grades included, so grades written after Task 21b are kept. Dependent: a case-set version listing a case id no loadable case has; a benchmark run whose set version is missing or such a version; a replay, grade, diff judgment, over-size pair or judge check whose case is not loadable or whose benchmark run is missing. Each pass recomputes from the store, so a rerun after a kill finishes the job
- [x] `cli/commands/benchmark_prune.py`, mounted as `prune-legacy`: prints the count per record type and deletes nothing; `--yes` deletes with `MetrologyStore.delete_record` and prints what it removed. Touches only files whose envelope it read; leaves diff sidecars
- [x] Tests `tests/benchmark/test_legacy_prune.py` with a temp store holding each legacy type, a legacy 426 slice case, its set, run, replay and judgment, and public records:
  1. Listing counts every legacy and dependent record and deletes nothing
  2. `--yes` removes them, an absence-only grade of grader version 2 included; public cases, sets, replays and grades and a current-version implementation grade (absence-only and with a result) remain; afterwards a store scan logs no "Skipping unreadable metrology record" WARNING
  3. `--yes` killed after the cases are deleted, or after the sets are deleted and before the runs (simulate by deleting those records first), then rerun → removes every remaining dependent record
  4. Nothing to remove → zero counts, exit 0
  5. A delete that fails → ERROR logged, exit non-zero, a rerun continues
  - [x] Success: tests pass; pyright is clean
- Decision: the prune also reports (and leaves alone) record files that are not JSON objects; deletion order is cases, sets, runs, then the rest; a failed delete is logged at ERROR, the others still go, exit 1.

**Commit**: `feat: add sq benchmark prune-legacy for records the new code cannot load`

### Task 34: Docs and changelog
- [x] `commands/sq/benchmark.md` and `commands/agents/sq-benchmark/SKILL.md`: remove `fix-cases` and `yield`; describe `slice-cases build`/`sample`, `run` with repeatable `--repo`, `judge`, `judge-check`, `report` and `prune-legacy`; `tests/cli/test_benchmark_slash_command.py` passes
- [x] `docs/PIPELINES.md` (or the `sq run` docs it points to): `--until STEP`
- [x] `CHANGELOG.md` `Unreleased`: added (`--until`, multi-project slice build, `sample`, `judge-check`, head-to-head report, `prune-legacy`); changed (slice replays run P6 with review; judge per pair with reasons; grade measures counts; leak is a flag); removed (fix cases, qualification, hidden-test grading, `fix-cases`, `yield`); a note to run `sq benchmark prune-legacy`
  - [x] Success: `grep -rn "fix-cases\|benchmark yield" commands docs` finds nothing

  Decision: the 420 architecture doc and design-review-recall-cases.md keep their mentions of fix-cases and yield: they are the historical record (the architecture's 428 amendment already says it holds where they disagree), and the Success grep covers only commands and docs.

**Commit**: `docs: document the head-to-head benchmark commands`

### Task 35: Validation and the free walkthrough steps
- [x] `ruff format`, `ruff check`, `pyright` (zero errors), `pytest -q`
- [x] Technical requirements: `grep -rn "requalify\|fairness\|CaseDrop" src/` finds nothing; `grep -rn "hidden_tests" src/` finds only the identity key list; `grep -rn "qualification_repeats" src/` finds nothing; in every test added by this slice the writer, the judge and the PM's keys are scripted doubles (no model call)
- [x] Walkthrough step 1, listing only: `sq benchmark prune-legacy` prints counts and deletes nothing
- [x] Walkthrough step 2: build `--set all` on squadron, amoeba, `~/source/repos/manta/trading-data` and `~/source/repos/manta/migratory`; expect a line per slice, more than 100 cases, `case set all v1`, no cost printed. Fewer than 100: diagnose from the printed reasons, fix the build if a reason is wrong, note the outcome here
  Decision: the build first failed on migratory slice 508 ("git could not resolve its landing"). `git branch --list` marks a branch checked out in another worktree with `+ `, and `parse_slice_branch` in `src/squadron/review/git_utils.py` did not strip that marker. It now strips `*` and `+` markers, with a test in `tests/review/test_git_utils.py`. After the fix, 508 reads `landed_elsewhere`; the build then gave 154 cases.
- [x] Walkthrough step 3: `sq benchmark slice-cases sample --from all --set first15 --count 15 --seed 1`; at least two projects in the sample
- [x] Walkthrough step 4: in a scratch clone of squadron, `sq run P6 <a sampled squadron slice> --until revise-code --dry-run` lists `branch-0`, `implement-1`, `close-out`, `revise-code` and nothing after
- [x] Walkthrough step 8: `sq benchmark report <public benchmark id>` (a public benchmark from the store) prints the same text as the target's build of `sq` run from a temporary worktree of the target (`git worktree add <tmp> <target>`, `uv run sq …`, then `git worktree remove <tmp>`)
  - [x] Success: each step's output matches; notes under this task for any step fixed

Decision: the full suite ran before the marker fix and the touched tests (tests/review, tests/metrology: 1205 passed) after it.

**Commit**: `test: validate slice 428 and record the walkthrough`

### Task 36: The pilot ranking (calls models)
The first ranking is a pilot: 5 slices, two writers (sonnet and opus) and the shipped code. That is 10 replays and 25 pairs (per slice: one writer against the other, each writer against shipped, each writer's before-review result against its final result), so 50 judge calls. It answers whether the judge's picks hold in both orders and whether its reasons stand up when the PM reads them. The 15-slice, four-writer ranking is not part of this slice; the PM decides on it after reading the pilot. The judge and the grading reviewer are `sol-r` (OpenRouter), not `sol`: the PM's OpenAI plan quota is too small for it.
- [x] Back up the store first, so the prune can be undone: copy the store directory (`sq config get metrology.store_dir`, default `~/.config/squadron/metrology`) to `<store>.pre-428-prune-<YYYYMMDD>`; then `sq benchmark prune-legacy --yes`; a store scan logs no unreadable-record warning
- [x] `sq benchmark slice-cases sample --from all --set pilot5 --count 5 --seed 1`
- [x] From the squadron checkout, run `sq benchmark run --set pilot5 --model sonnet --model opus --samples 1 --max-cost-per-replay 20 --max-cost 200 --repo` with the four checkouts, in the background. It prints its bound first; it is resumable: after a stop, rerun the same command (recorded replays are skipped); after a usage-limit stop, rerun after the printed reset time with `--retry-harness` added, so the stopped replay runs again. Note the benchmark id here
- [x] `sq benchmark grade <id> --review-model sol-r --max-cost 5 --repo …` (same four)
- [x] `sq benchmark judge <id> --judge-model sol-r --judge-cost 0.50 --max-cost 30 --repo …`; `judge --judge-model sonnet` refuses, naming sonnet as a writer
- [x] `sq benchmark report <id>`; save the text under `project-documents/user/reference/head-to-head/<YYYYMMDD>-pilot-ranking.md` with YAML frontmatter per `file-naming-conventions.md`, the benchmark id, the commands run and their bounds
  - [x] Success, as the Project Manager accepted on 2026-12-09: the pilot ran `run`, `grade`, `judge` and `report` on real slices and its result is saved. It ranked no case; the original test (5 ranked cases and a noise share) was not met and is left to a later run

If fewer than 5 are ranked: draw again with `sample --from all --set pilot<N> --count <N> --seed 1` for a larger N, rerun `run`, `grade`, `judge` and `report` on that set, and note the reason and the new benchmark id under this task. The PM's `judge-check` sample is the PM's to do after this task; the report's PM-check line shows no checks until then.

Decision (backup and prune): store copied to ~/.config/squadron/metrology.pre-428-prune-20261209 (1843 files, 65M); `prune-legacy --yes` removed 267 records (no public record). A store scan still logs 3 'Skipping unreadable metrology record' warnings for `snapshot-*.json` code_snapshot records dated 22 Oct 2026 (python/javascript metrics missing); they are not benchmark records, predate this slice, and are left alone.

Decision (two harness bugs found by the first real replays, both fixed in the working tree with tests, to go into this task's commit): (1) `cf init` 0.19.31 appends `.context-forge.local.toml` to the sandbox's tracked `.gitignore`, so P6's branch step refused the tree ('working tree not clean: .gitignore'): `SliceCaseRunner` now undoes tracked edits after registration and excludes new files in the sandbox's `.git/info/exclude` (tests/benchmark/test_slice_runner.py, both with and without a tracked .gitignore). (2) A sandbox never fetches submodules, so a start commit where `project-documents/ai-project-guide` is a submodule has no templates and P6's `cf validate` fails: `slice-cases build` now rejects such a slice as `no_guide_at_fork` (squadron slices before the guide became tracked files, and all of migratory). `all` is now v2 with 74 cases (80 slices rejected as no_guide_at_fork), not 154; the design's walkthrough step 2 expectation of more than 100 cases no longer holds and must be corrected in the completion step. `pilot5` is v2 (amoeba 2, squadron 2, trading-data 1); a larger draw `pilot15` (seed 1) exists.

Note (replays): replays of the first benchmark (bench-ddbaa1f8faf98828, pilot5 v1) were discarded after the bug fixes except one. A full-slice replay takes 12 to 55 minutes (trading-data slice 222: sonnet 12 min, opus 19 min; slice 924 sonnet 32 min), and this environment kills any command after 40 minutes (10 foreground plus 30 background; background shells are blocked by a hook), so a replay longer than that restarts from nothing on every rerun. Squadron slices 929 and 366 and the amoeba slices never finished in 40 minutes. On `pilot15` (bench-56b04f759f304e73) three replays are recorded: trading-data 222 sonnet and opus (outcome blocked: the writer paused on a missing test database, diff kept) and trading-data 924 sonnet (committed). Nothing is graded or judged yet.

Decision (pilot, 2026-12-09): the replays were run from a session with no time limit on the original `pilot5` draw, as benchmark `bench-fe61c88717e8c9c1`. Of 10 replays, 5 committed, 3 blocked on resources a sandbox lacks, and 2 stopped at the $20 cap. `report` ranked 0 of 5 cases: the runner registered each sandbox with cf under its random directory name, cf writes that name into the context prompt, so the two replays of a case never had the same prompt hash. Fixed with a test (`_project_name`); these records cannot be ranked, and the Project Manager accepted the pilot as it stands. Also fixed: the first-review commit lookup matched the step name `implement`, which P6 records as `implement-1`; it now matches the step type. `grade` needs `--review-cost` for a reviewer with no stored grade (0.40 used). Results and what a real ranking needs: `project-documents/user/reference/head-to-head/20261209-pilot-ranking.md`. The design's walkthrough expectation of more than 100 cases is corrected to the 74 that have guide templates at their fork.

**Commit**: `docs: add the pilot head-to-head ranking`
