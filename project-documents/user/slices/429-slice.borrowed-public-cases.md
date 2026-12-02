---
docType: slice-design
slice: borrowed-public-cases
project: squadron
parent: user/architecture/420-slices.model-benchmark.md
dependencies:
- 421
- 423
- 424
- 425
interfaces: []
dateCreated: 20261202
dateUpdated: 20261202
status: complete
turns: 72
promptTokens: 5249749
cachedTokens: 4886420
cacheWriteTokens: 363223
completionTokens: 94389
durationSeconds: 2413.4
costUsd: 10.566577
usageRounds: 3
pricedRounds: 3
usageByModel:
  claude-fable-5-2:
    rounds: 3
    costUsd: 10.5665765
    completionTokens: 94389
revision_number: 2
---

# Slice Design: borrowed-public-cases

## Overview

Squadron's own history gave too few test-graded cases to compare writers: fix-case qualification kept 1 of 108 candidates. This slice borrows cases from SWE-bench Verified, a public set of real repository issues that are graded by each repository's own tests, and runs them through the existing benchmark stack.

Each writer configuration runs each case in two arms: the producer alone (`--producer-only`, as today) and the producer with a review loop. The recorded diffs are handed to the set's own grader. The report gives the resolved rate and the cost per configuration and arm, with paired differences.

The plan's precondition, a one-case trial on the PM's arm64 Mac, was run on 20261202 and passed (see D1).

## Value

User-facing. It answers whether a cheap writer with the review loop matches an expensive writer alone, and what each costs per resolved case, on about 50 cases whose pass or fail comes from tests nobody at squadron wrote.

The number to read is a difference: loop on against loop off for one model, or one configuration against another on the same cases. Public cases can be in a model's training data, so an absolute resolved rate is not a result.

## Technical Scope

Included:

- A `public` case kind, a loader that samples the set and builds cases, and a `sq benchmark public-cases` command group.
- A container sandbox: the case's published image runs the repository's environment, and the producer works on a history-free copy of its tree on the host. The producer reaches the container only through a relay that squadron runs on the host (D11).
- An optional review on the `fix` step and a `fix-reviewed` pipeline, which is what the loop-on arm runs.
- A second arm in `sq benchmark run` for public sets, and the fields that record a loop-on replay.
- Grading through the set's own harness, a grade record, and a report for the kind.
- Leak rules for the set's dataset and for downloads of the case's package.

Excluded:

- Slice-sized public work, and any set other than SWE-bench Verified.
- Lint, type-check, snapshot and grading-review signals for public cases. The repositories carry no tool config squadron knows, and the set's tests are the grade.
- Pairwise judging of public diffs.
- Pooling public cases with history cases in a set or a report table.
- Running the producer inside the container, and building images locally.
- Concurrent replays (architecture non-goal).

## Dependencies

### Prerequisites

- Slices 421 (sandbox, scrubbed environment, case record), 423 (`fix` pipeline), 424 (replay runner, `--producer-only`, leak scan), 425 (grade command, report, paired statistics). All complete.
- Not slice 428. D2's `BenchmarkCase.build` call passes an empty tuple for every test-set, fixture and grader-command field, so it holds whether or not 428 has removed some of them, and this slice can be implemented before or after 428, as the plan's dependency list already says.
- Docker with x86 emulation on the host. Confirmed on the PM's machine: Docker 28.1.1, Docker Desktop, `linux/amd64` containers run.
- `uv`, which runs the pinned harness in its own environment. Squadron takes no new Python dependency.
- Network access to Docker Hub and Hugging Face during `public-cases import`. A run and a grade need neither once the images are local.

### Interfaces Required

The existing benchmark, pipeline and metrology interfaces, named in the decisions that use them. Nothing outside squadron is called except the `docker` CLI and the pinned harness.

## Architecture

### Component Structure

New modules in `squadron/benchmark/`:

| Module | Responsibility |
|---|---|
| `public_harness.py` | SWE-bench Verified's names as constants (dataset name, the row fields read, the container working directory, the environment activation command), and the pinned harness run through `uv`: export rows, evaluate a predictions file, read per-instance reports. The only module that names a SWE-bench field or knows the harness's command line and report layout. |
| `public_import.py` | Seeded sampling, qualification, case and case-set building. |
| `container_sandbox.py` | `ContainerSandbox`, which satisfies the benchmark's `ReplaySandbox` protocol. |
| `testbed_relay.py` | The host-side relay that runs `testbed` commands in one container (D11). |
| `public_runner.py` | `PublicCaseRunner`, the `CaseKindRunner` for `CaseKind.PUBLIC`. |
| `public_grade.py` | Groups committed replays, writes predictions, calls the harness, writes `PublicGrade` records. |
| `report_public.py` | The report for a public benchmark (D9). |

Names the implementation added (20261202):

- `public_harness.py` also holds `ExportedRows` (the exported rows and the dataset revision), `HarnessRun` (how one harness subprocess ended: return code, timeout, wall seconds), `InstanceReport` (one instance's verdict, test counts and detail), `PUBLIC_IMAGE_PLATFORM` (`linux/amd64`, passed to `docker pull` so an arm64 host finds the manifest), `diff_files` and `patched_test_files`. `metrology/public_case_models.py` holds `public_candidate_key` and `PublicCandidateKey`.
- Import is split into `public_import.py` (qualification and case building), `public_import_set.py` (the set and its versions) and `cli/commands/benchmark_public_cases.py`. The container sandbox is split into `container_sandbox.py`, `container_stage.py` (the staging checks, the copy and the environment identity) and `container_instructions.py` (what is written into the tree for the producer).
- Public run: `public_runner_wiring.py`, `public_run_checks.py` (the run's planning checks) and `public_leak_facts.py`. The fix runner moved from `case_runners.py` to `fix_case_runner.py`, which also holds `FixPipelineDriver`, shared with `public_runner.py`.
- Grading is split into `public_grade_plan.py`, `public_grade.py`, `public_grade_verdict.py` and `public_grade_docker.py`, with the command in `cli/commands/benchmark_grade_public.py`. The harness's logs go to a directory in the system temporary directory, not below the benchmark root, so a sweep never reaches them.
- The report is split into `report_public_models.py`, `report_public.py` and `report_public_render.py`, with the command in `cli/commands/benchmark_report_public.py`. `grade_matrix.py` gained `row_key_of_config`.
- Files over the ~300-line guide, each one concern: `public_harness.py` (413: the one module that knows the harness), `testbed_relay.py` (393: server, client script and protocol), `public_import.py` (378), `container_sandbox.py` (331), `benchmark_grade.py` (336, already over; dispatch only) and `benchmark_run.py` (314).

Also new:

- `metrology/public_case_models.py`: `PublicQualification`, `PublicGrade`.
- `metrology/public_case_store.py`: `PublicCaseRecordStore`, shaped like `SliceCaseRecordStore`. It holds the public records and the `public_rows` sidecar kind. `benchmark_store.py` (293 lines) and `grade_store.py` (297) are at the size limit, so the records do not go there.
- `benchmark/public_runner_wiring.py`: registers the public runner, as `slice_runner_wiring.py` does for slice cases. `production_deps.py` is 256 lines, so the registration does not go there. `production_deps` picks the sandbox by kind, and its `_Sandboxes` builds and remembers both kinds, so `--keep` lists kept public sandboxes.
- `benchmark/confinement.py`: `confine_producer`, moved out of `BenchmarkSandbox` so both sandboxes share it (D11).
- `data/pipelines/fix-reviewed.yaml` (D4).
- `cli/commands/benchmark_public_cases.py`.
- `data/benchmark/export_public_rows.py`: a short script that runs inside the harness's `uv` environment and writes the sampled rows as JSON. It is package data, found at run time through `squadron.data.data_dir()`, not an importable squadron module. It is excluded from pyright because it imports the harness's libraries.

Paths below are relative to `src/squadron/`, except the last three rows (`pyproject.toml`, `commands/sq/benchmark.md` and `docs/PIPELINES.md`), which are relative to the repository root.

Existing files changed:

| File | Change |
|---|---|
| `metrology/benchmark_models.py` | `CaseKind.PUBLIC` |
| `metrology/benchmark_replay_models.py`, `benchmark_replay_enums.py` | `ReplayArm`, `ReviewLoopOutcome`, two optional fields on `ImplementationReplay`, `ProducerOutcome.REVIEW_FAILED` (D7) |
| `benchmark/case_runners.py` | `ReplaySandbox.start_sha`; `CaseKindRunner.arms` and an `arm` parameter on `run`; `Requalification` gains `PublicQualification` |
| `benchmark/replay_one.py`, `replay_records.py` | `replay_one` takes the arm and diffs from `sandbox.start_sha`; `ReplayFields` and `build_record` carry `arm` and `review_loop` |
| `benchmark/replay_outcome.py` | usage over every loop round, `review_failed`, the review-loop summary (D7) |
| `benchmark/bench_plan.py` | arms in the replay list and the record id (D7) |
| `benchmark/bench_refusals.py` | the public-only set rule, in `check_plan` (D2) |
| `benchmark/sandbox.py` | `BenchmarkSandbox.start_sha`; the `.stage` suffix in `SIBLING_SUFFIXES`; the orphan sweep lists containers by label (D5) |
| `benchmark/bench_runner.py` | uses `sandbox.py`'s `SIBLING_SUFFIXES` in place of its own copy |
| `benchmark/production_deps.py` | picks the sandbox by case kind and builds both kinds in `_Sandboxes`; `PublicCaseRunner` is registered in `public_runner_wiring.py`, not here |
| `benchmark/leak_rule_source.py`, `leak_rules.py`, `leak_git_package.py`, `leak_scan.py` | public-case facts, the dataset match, the download verbs, `LEAK_RULES_VERSION` (D10) |
| `cli/commands/benchmark_grade.py` | dispatch by kind in `grade` and `report` (D8, D9) |
| `cli/commands/benchmark_replay_show.py` | prints the arm and the review-loop summary |
| `config/keys.py` | `benchmark.public_pull_timeout_s`, default 3600 |
| `pipeline/steps/fix.py`, `pipeline/steps/review.py`, `pipeline/actions/review.py` | the `review` key, the cf rule, the default diff base (D4) |
| `pipeline/commit_plan.py`, `pipeline/commit_message.py`, `pipeline/steps/commit.py`, `pipeline/actions/commit.py`, `pipeline/fix_commit.py` | `CommitSubject.FIX_REVISION`, its plan function, and the commit step's `commit_subject` form (D4) |
| `pipeline/control_params.py`, `pipeline/executor.py` | the reserved param `RUN_FIRST_HEAD`, set by the executor (D4) |
| `data/pipelines/review.yaml` | its review step passes `slice: "{slice}"` (D4) |
| `replay/history_free_sandbox.py` | `checked_output`, an optional `timeout_s` on both command methods, and `write_sandbox_lock` (D5) |
| `metrology/models.py`, `metrology/content_sidecars.py`, `metrology/grade_models.py` | the two public record types and their optional fields, `SidecarKind.PUBLIC_ROWS`, `GradeAbsence.GRADER_INFRA_FAILURE` (D2, D8) |
| `benchmark/run_services.py`, `cli/commands/benchmark_run.py`, `cli/commands/benchmark.py` | the public leak-facts check, the container sweep and the preflight in `run`; registering the `public-cases` group (D3, D5, D10) |
| `pyproject.toml` | the `live_docker` marker and its default deselection; pyright excludes `src/squadron/data/benchmark` |
| `commands/sq/benchmark.md` | the new subcommands and public sets under `run`, `grade` and `report` |
| `docs/PIPELINES.md` | the `fix` step's `review` key and `fix-reviewed` |

Test doubles that must gain the new members: `FakeSandbox` in `tests/benchmark/test_replay_one.py` and `test_fix_case_runner.py`, `SandboxDouble` in `slice_runner_support.py` (`start_sha`), and the runner doubles in `test_replay_one.py`, `test_mixed_kinds.py` and `test_bench_refusals.py` (`arms`, `arm`).

Docker is driven through the existing `ProcessRunner` and the `docker` CLI. No Docker SDK is added.

### Data Flow

**Import.** `export_public_rows.py` writes the set's rows and the dataset revision → rows are ordered by a seeded hash and filtered → each candidate is qualified: pull its image, enter a `ContainerSandbox`, run the harness on the gold patch → a qualified candidate becomes a `BenchmarkCase` with its row stored as a content sidecar → the first `--count` qualified cases become a versioned `CaseSet`.

**Run.** For each case, sample, config and arm: `ContainerSandbox` builds the tree, starts the container and the relay → `PublicCaseRunner` runs `sq run fix-reviewed`, with `--producer-only` for the producer-only arm → `replay_one` scans transcripts, stores the diff from the sandbox's start commit and writes an `ImplementationReplay`.

**Grade.** Committed replays without a grade are grouped by (config, arm, sample) → each group's diffs become one predictions file → the harness evaluates it against a JSON file of the stored rows → each instance's report becomes a `PublicGrade`.

**Report.** `sq benchmark report` builds the public report from replays and `PublicGrade` records.

### State Management

- The metrology store holds every record. Cases, replays and grades are resumable as they are for other kinds: a rerun skips what has a record.
- Sandboxes live under `benchmark_root()` as today. Each container is named after its sandbox id and carries two labels: the benchmark root and the sandbox id. The staging directory is the sandbox path with the `.stage` suffix (`STAGE_SUFFIX` in `sandbox.py`), which is in `SIBLING_SUFFIXES`, so the sweep pairs it with its sandbox's lock. A sweep called with `containers=True` also lists containers that carry this root's label, so it never reaches another root's containers, and removes each one whose sandbox has no live lock, whether or not its directory exists. There, a missing `docker` or a failed listing logs a WARNING and the directories are still swept. A sweep without `containers=True` makes no docker call. The public paths (import, a run whose set holds public cases, public grading) get the container sweep as their own two-argument callable, `partial(sweep_benchmark_orphans, containers=True)`; fix and slice paths keep calling `sweep(runner, root)`.
- The relay is a thread of the `sq benchmark run` process, so it ends with that process.
- The harness writes its logs to a temporary directory outside `benchmark_root()`, removed when the group's grades are written. A failed harness run logs the end of its output at WARNING.
- Images are never removed by squadron.

## Technical Decisions

### D1 — The trial passed, so the slice is designed
Status: decided

The trial is recorded in the slice plan's entry for 429 (20261202, `sympy__sympy-20590`); it ran harness 5.0.2. It covered one pure-Python repository; qualification at import (D3) measures every sampled case and rejects one that times out. Two facts from it shape D5:

- The image's `HEAD` is a harness commit on top of the dataset's `base_commit` that changes file modes only.
- The image's repository also holds later history: 58 commits not reachable from `HEAD`, and 75 tags.

### D2 — A `public` case kind on the existing case record
Status: decided

- `CaseKind.PUBLIC` is added. A public case is a `BenchmarkCase` with:
  - `project_id`: the canonical remote identity of the repository's GitHub URL, from `normalize_remote_url`.
  - `start_sha`: the row's `base_commit`.
  - `task_text`: the row's `problem_statement`, unchanged.
  - `reference_sha`: the sha256 of the stored row. The reference of a public case is the row (gold patch, test patch, test lists, image, evaluation script), not a commit. No code runs git on this field for a public case (D10 covers the leak source).
  - Every test-set, fixture and grader-command field that `BenchmarkCase.build` takes when this slice is implemented: an empty tuple. Today those are `hidden_tests`, `hidden_fixtures`, `superseded_tests`, `excluded_tests` and `grader_commands`. 428 removes some of them, and this slice reads none. The set's test lists stay in the row.
  - `provenance.source_ref`: the set name, instance id and dataset revision.
- Because `reference_sha` is in the case identity, a changed row makes a new case, as the architecture requires.
- The row is a content sidecar keyed by that hash, because a `PASS_TO_PASS` list can run to hundreds of names and records stay coarse. What the case does not hold (image reference, image id, distribution name) is on its `PublicQualification`.
- A set that holds a public case holds only public cases: `public-cases import` builds such sets, and planning refuses a set that mixes `public` with another kind. The refusal is in `bench_refusals.check_plan`, not in `bench_plan.py`. Fix and slice cases still mix as today.
- Rejected: a separate record type for public cases. Case sets, plans and replay records key on `BenchmarkCase`.

### D3 — Import: seeded sample, qualified in the sandbox and by the gold patch
Status: decided

- `sq benchmark public-cases import --set NAME --count N --seed S [--repo OWNER/NAME ...]`.
- Candidates are ordered by sha256 of the seed and the instance id, so a sample is reproducible and grows without reshuffling. `--repo` limits candidates to those repositories. Images of one repository share most layers, so fewer repositories means much less to pull.
- Each candidate is qualified in order until N qualify. A candidate qualifies only if all three hold:
  1. Its image pulls within `benchmark.public_pull_timeout_s` (default 3600; the trial's pull took 1500 s).
  2. A `ContainerSandbox` enters on it (D5), so every check a replay depends on has passed, and the container reports exactly one editable distribution installed from the working directory. Its name is recorded.
  3. The harness resolves the gold patch within `benchmark.suite_timeout_s`.
- Each attempt produces a `PublicQualification` (stored only as the next bullets say): instance id, row digest, image reference, image id, environment identity digest, harness version, dataset revision, distribution name, wall seconds, and `outcome`, `rejection` and `detail` as `FixQualification` names them. Its id comes from the instance id, the row digest, the image reference, the harness version and the environment identity digest (empty when no sandbox was entered). Import skips a candidate that has a record matching the first four, which are known before a pull. So a rerun pulls no image for a recorded candidate, and a changed row is qualified again.
- Import runs the orphan sweep, containers included, before the first candidate.
- Only a qualified record or a final rejection is stored, and only those are skipped by the next import. The final rejections are `FINAL_REJECTIONS` (in the metrology models): gold not resolved, no editable distribution, several editable distributions, instruction file tracked. A rejection a retry can change (pull failed, pull timeout, sandbox failed, gold timeout, harness failed) is logged at WARNING and counted but not stored, so the next import tries that candidate again.
- A tracked `CLAUDE.md` or `AGENTS.md` raises `InstructionFileTracked`, a `SandboxError` subclass defined in `container_sandbox.py`, which qualification records as `instruction_file_tracked`.
- If the candidates run out before N qualify, import writes no set and ends with an error giving the qualified count and the rejections by reason. The qualification records stay, so a rerun with a smaller count or more repositories repeats no work.
- Importing into an existing set name writes the set's next version, holding the first N qualified candidates in seed order, whether N is larger or smaller than before. Earlier versions and their results stay. If the list equals the latest version, nothing is written.
- On success import prints each case id with its instance id.
- Import makes no model call. Before the first pull it prints the candidate count and that the bound is $0.00, then the pull and evaluation time for each case as it finishes.
- The harness version is one constant, `PUBLIC_HARNESS_VERSION`, and the dataset revision is read at export and recorded. The grader later evaluates against the stored rows, not against the live dataset.
- The export runs under `benchmark.public_pull_timeout_s`. If it fails or times out, import ends with an error naming the export and writes nothing.
- Rejected: stratifying by repository or difficulty. The comparison is paired within a case.

### D4 — The loop: an optional review on the `fix` step, and a `fix-reviewed` pipeline
Status: decided

The plan left open what the fix pipeline runs after the producer. Today it runs nothing: `fix.yaml` is one step, and `FixStepType.producer_only_config` says it has no review to strip.

- The `fix` step accepts an optional `review` key, shaped as `implement`'s is (`review: { template: code, model: ... }`). With it, the step expands to its current actions followed by a review of the fix. The review comes after the fix commit, because its diff is read from commits (below). `producer_only_config` removes the key, which is the seam 424 built for this.
- A new built-in pipeline, `fix-reviewed`, is the `fix` step with `review`, followed by a `revise-code` loop with `implement.yaml`'s controls: until `review.pass`, accepting `review.concerns_or_better`, `skip_if_met`, `on_exhaust: checkpoint`, with `max-revisions` and `review-model` as params whose defaults match `implement.yaml`.
- The loop's body is a revise dispatch fed by the review, then a `commit` step, then a review. It does not use `commit_each_iteration`: that option takes its commit scope from a slice or plan, which a fix has not, and it commits after the review, which would leave each round's revision out of the review's diff.
- The body's commit has a new subject, `CommitSubject.FIX_REVISION`. The commit action routes it, as it routes `FIX` to `_fix_commit`, to a new plan function, `fix_revision_commit_plan` in `pipeline/fix_commit.py`. That function needs no slice and no fix report. It stages every changed path except those under `REVIEWS_DIR`, so no review file enters a commit or the next review's diff, in production or in a sandbox. The message is the commit step's explicit `message` parameter, which `fix-reviewed.yaml` sets to `fix: revise after review`. A round that changed nothing makes no commit and does not fail, as the commit action already behaves.
- **The commit step.** The `commit` step type (`pipeline/steps/commit.py`) is today the guarded commit of named paths (#292): it requires `paths`, needs cf, and refuses when HEAD moved since the run started, which the fix commit always does. It gains a second form, `commit: { commit_subject: fix-revision, message: ... }`, with `commit_subject` added to the step's known keys. That form needs no `paths` and no cf, and expands to an unguarded commit action carrying the subject and message. Giving both `paths` and `commit_subject`, or any other subject, is a validation error. The commit action routes `FIX_REVISION` before its guard check. `sq _commit --subject fix-revision --message M` builds the same plan, because it runs the action. The `match` statements on `CommitSubject` in `commit_plan._candidates` and `commit_message.compose_message` gain a `FIX_REVISION` case that raises, as `FIX` does.
- **A review's slice.** A review action receives the pipeline's params merged under its own config, so today a slice-less review step still resolves a pipeline `slice` param through cf. A review's slice is now its own step config's `slice` only: the review step and the `fix` step's review always write `slice` into the action config, `None` when the step has none, so a pipeline `slice` param no longer reaches a slice-less review. That makes "needs cf only with `slice` in the step config" exact. `review.yaml`'s new `slice:` line therefore carries the slice as well as restoring the preflight.
- **The review's diff base.** The `code` review template requires no input, so a slice-less review with no `diff` covers the working tree today. `RUN_START_HEAD` is set at every invocation, a resume included, because the guarded commit needs that, so it cannot be the base. The default base is a new reserved param, `RUN_FIRST_HEAD` (in `control_params.py`), which the executor sets only when the run's params lack it, so a resume keeps the fresh run's head. The default applies only to a review with no `slice`, `plan`, `diff`, `files` or `input` param whose template declares a `diff` input. It writes the bare SHA, which `normalize_diff_spec` turns into `<sha>...HEAD`, so the review reads every commit of the run: the fix, then each revision. Without a first head the review behaves as it does today.
- `fix.yaml` is unchanged, so a production `sq run fix` still runs no review.
- Both arms run `fix-reviewed`. The producer-only arm adds `--producer-only`, which strips the review and skips the loop, so the two arms share one prompt and one pipeline.
- A `review` step that names no slice no longer requires Context Forge, because a public repository is not a cf project. A review with a slice still does. `review.yaml` takes its slice as a pipeline param, so its step now passes `slice: "{slice}"` as the other pipelines do, and `sq run review` keeps its up-front refusal.
- A loop that runs out of revisions pauses as `implement`'s does, and the benchmark answers the pause with 424's standing answer.
- Rejected: a loop built inside the benchmark. The architecture requires replays to run production pipelines.

### D5 — The container sandbox
Status: decided

`ContainerSandbox` satisfies `ReplaySandbox`. `production_deps.py` builds it for a public case and `BenchmarkSandbox` for every other kind. It composes `HistoryFreeSandbox`, which already builds a one-commit repository.

On enter:

1. Write the sandbox lock, before `docker create`, so a concurrent sweep never takes the stage for an orphan. Failure cleanup removes it last.
2. Copy the image's working directory out of a created, never started container into the staging directory, the sandbox path with the `.stage` suffix.
3. Check that the staged repository's `HEAD` and the case's `base_commit` differ in file modes only: `git diff --raw --no-abbrev <base_commit> HEAD` in the stage, where every line must be a modified file (`M`) whose old and new blob ids are equal. Any other line is a content difference and refuses. (Not `--numstat`: it reports every binary file as `-  -`, mode-only or not, and the sympy image has binary files with mode changes.)
4. Enter a `HistoryFreeSandbox` whose source is the staged repository and whose start commit is that `HEAD`. The tree is one commit with no later history and no tags.
5. Copy into the tree every staged file the tree lacks (the installed build files, which git ignores), then remove the staging directory.
6. Check that `git status` is clean. HEAD stays detached at the staged `HEAD`, as `HistoryFreeSandbox` leaves it; the runner's `checkout_branch(PRODUCER_BRANCH)` creates the branch `benchmark-replay`.
7. Start a detached container (`docker run -d`) from the image with the tree mounted at the working directory and with no network, running until the sandbox exits.
8. Write the instruction file and the `testbed` wrapper, and start the relay (D11).

- A failure at any step leaves `__enter__` as a `SandboxError`, including an `OSError` from a file copy, a write or the relay's socket bind. Before it leaves, the container is removed, then the staging directory, the tree and the lock, so no copy of the later history outlives a failed enter. A kill leaves the lock, and the sweep removes the rest.
- Every `docker` call goes through `HistoryFreeSandbox.checked` (or `checked_output`, which returns stdout, for the identity calls), which turn a non-zero exit, a timeout and a missing program into `SandboxError`. Both take an optional `timeout_s`; `None` keeps `SANDBOX_COMMAND_TIMEOUT_SECONDS`. `replay_one` already records the error as `environment_failed`, a harness absence. `docker create`, `cp`, `run`, `rm` and `inspect` run under `benchmark.install_timeout_s`. `docker pull` runs only at import, under `benchmark.public_pull_timeout_s`; a run whose image is not local fails the enter.
- `ContainerSandbox` prepares the scrubbed home and `<id>.out` as `BenchmarkSandbox` does. The sandbox also lists `REVIEWS_DIR` in `.git/info/exclude`, so no review file reaches a sandbox diff even if a revise round runs `git add -A`. Containers carry two labels: the benchmark root and the sandbox id.
- On exit the relay stops and the container is removed, in a kept sandbox too. Then the tree and the lock are removed as today. If `docker rm` fails, a WARNING is logged and both stay for the sweep.
- **The producer runs on the host**, in the scrubbed environment, as for every other kind. It edits the mounted tree and runs git there. There is no language adapter: its `PATH` is the sandbox home's `bin` (`git`, `uv`, `testbed`) and the system directories. `docker` is not linked into `bin`, and no Docker variable is passed through.
- **The container has no network.** Nothing inside it can fetch the upstream repository or a later release. A test that needs the network fails for the producer in every config and arm alike; the grade comes from the harness, which runs its own containers.
- **The instruction file** is `CLAUDE.md` and `AGENTS.md` in the tree. It says that commands which import or test the project run through `testbed`, that editing and git run as normal, that the issue text is complete as given, and that the project names no format, lint or type-check gate, so the gate is the tests for the area touched. It names no test file and no test command. `instruction_files()` already records its hash on the replay.
- **Excluded paths.** The instruction files are listed in `.git/info/exclude`, so no commit and no stored diff takes them. Review files are left out by the revision commit (D4). Every other changed path that git does not ignore is committed, in both arms, as the production fix commit does.
- **Environment identity** is built by the sandbox from `docker image inspect` and the container's Python, in `EnvironmentIdentity`: `lockfile_path` is the image reference and `lockfile_sha256` is the image id, because the image is what locks this environment. `interpreter_version` is the container's Python, `installer_version` the Docker server version, and `platform` the container platform with the host architecture.
- **Requalification** returns the case's stored `PublicQualification` whose environment identity digest and harness version match the current ones. When none matches, it runs the gold evaluation again and stores the result as a new record. A case that does not qualify is dropped with that reason.
- Rejected: installing the repository on the host (these projects pin old interpreters and system libraries); running the producer in the container (it needs squadron, the agent CLI and its login inside every image); a host clone from GitHub as the tree (it lacks the image's compiled files).

### D6 — The diff is taken from the sandbox's start commit
Status: decided

- `ReplaySandbox` gains `start_sha`. `replay_one` diffs from it instead of from `case.start_sha`.
- `BenchmarkSandbox` gains the property, returning its `HistoryFreeSandbox`'s. The two are equal there, so fix and slice replays store the same diff as before.
- For `ContainerSandbox` it is the image's `HEAD`. The harness applies a prediction to that same commit in the same image, so the stored diff applies exactly.

### D7 — Arms, and how a loop-on replay is recorded
Status: decided

- `ReplayArm` has `producer_only` and `review_loop`. A `CaseKindRunner` declares the arms its kind has. Fix and slice runners declare `producer_only` alone, so every other replay still stops at the producer's commit.
- A plan's replays are case × sample × config × arm. The benchmark id formula is unchanged: arms follow from the case kind. `build_plan` takes case ids only today; it gains `arms_for: Callable[[str], Sequence[ReplayArm]]` (case id to arms), which `benchmark_run` builds from each case's runner. The per-replay output line names the arm. `PlannedReplay` gains `arm`, `ReplayFunction` gains an arm parameter, and `run_benchmark` passes it.
- `replay_one` and `CaseKindRunner.run` take the arm. A `producer_only` replay keeps today's record id. A `review_loop` replay's id is the same id with an arm segment appended, so existing records and their grades are untouched.
- `ImplementationReplay` gains two optional fields, read as their defaults from older records:
  - `arm`, default `producer_only`.
  - `review_loop`, default `None`: reviewer alias and model, the effort sent (read from the first review call's action metadata), max revisions, reviews run, revisions run, the final verdict, and the review calls' cost.
- `cost_usd`, `turns` and `wall_seconds` cover the whole run in both arms. `_usage` in `replay_outcome.py` reads only each step's last round today; it changes to read every round (`prior_round_results` and `action_results`), which `spent_usd` and so the per-replay cap inherit.
- `diff` is the start commit to the final `HEAD`, so a loop-on diff includes every revision.
- Outcomes are classified as today, with one addition, `ProducerOutcome.REVIEW_FAILED`: the head moved and a review action failed. It is checked after the cost cap and the pause, and before `producer_failed`. It is a harness absence in `_ABSENCE`, since a reviewer outage says nothing about the writer.
- `review_loop` drops the prompt identity: the review action stamps none, and the reviewer model and effort identify the call.
- The reviewer is `fix-reviewed`'s `review-model`, the param default of the loaded pipeline. The default is a recipe (`haiku-line-pass`), not a model alias, so it is classified as `sq review` classifies it, against the shipped recipes only (a replay's own `sq run` sees no other). An alias resolves to its model as `bench_config` does. A recipe keeps its name as the alias, and its model is its reviewers' models in recipe order, joined by `+`. An invocation whose reviewer alias differs from the one on the benchmark's recorded loop-on replays is refused, naming both aliases and models. The alias alone decides, because a review call records the model that answered, which need not equal the one requested.

### D8 — Grading by the set's own harness
Status: decided

- `sq benchmark grade` dispatches on the benchmark's case kind right after it loads the benchmark, before 425's planning. A public benchmark runs `public_grade.py` and nothing from 425's sandbox grader, so it needs no grading reviewer, review time limit or project repository.
- The cost rule holds: `--max-cost` is required as for any grade. Public grading makes no model call, so the command prints the evaluation count and a $0.00 bound. `--review-model`, `--review-cost` and `--keep` are refused for a public benchmark, since nothing they control runs.
- One harness run per (config, arm, sample) group: a predictions file with one entry per committed replay, evaluated against a JSON dataset file written from the stored rows.
- The harness is invoked as a subprocess through `uv` with `PUBLIC_HARNESS_VERSION` pinned, with one worker, and with `benchmark.suite_timeout_s` as its per-instance timeout. The whole subprocess is bounded by that timeout times the group's instance count, plus `benchmark.install_timeout_s`. Past that bound the harness is killed and every instance without a report is graded `grader_timeout`.
- Each instance's report becomes a `PublicGrade`: benchmark id, replay id, case, config, arm, sample, `resolved`, the passed and total counts of both test lists, the number of the set's test files the replay's diff edits, absence, harness version, image id, wall seconds. The benchmark id lets a benchmark's grades be found exactly. The grade's id holds the replay id and the grader digest, so a replay's grade under the current grader is found by id.
- `GradeAbsence.GRADER_INFRA_FAILURE` is added, class harness.
- Each (config, arm, sample) group gets a harness run id and a log directory derived from the benchmark and the group. Before a run, the containers carrying that run id and the directory are removed, so a killed earlier run leaves nothing behind.
- `--retry-harness` deletes a public benchmark's harness-absent `PublicGrade` records, so they are graded again. `--case` limits the instances graded.
- Public grading runs the Docker and `uv` preflight before any `PublicGrade` is written.
- Implementation names: `public_grade_plan.py` (`plan_public_grading`, `PublicGradePlan`, `PublicGraderIdentity`, `public_grader_identity`, `group_run_id`), `public_grade.py` (`grade_public`, `run_public_grading`), `public_grade_verdict.py` (the table above) and `public_grade_docker.py` (local image id, leftovers). The run id is `sq-` plus 16 hex digits of a digest of the benchmark id, config identity, arm and sample. The grade's `image_id` is the local image's id (`None` when it cannot be read). A Docker failure while clearing leftovers raises `PublicHarnessError` before any grade is written. The command holds the benchmark's grade lock (`.grade`) while it sweeps and grades, since clearing a run's containers would otherwise kill a concurrent grade's.

| Harness result | Grade |
|---|---|
| resolved | pass |
| patch applied, not resolved | fail |
| patch did not apply (no `report.json`; the instance is in the run summary's `error_ids` and its `run_instance.log` holds the harness's `>>>>> Patch Apply Failed` line) | `diff_apply_failed`, harness |
| infrastructure or ambiguous failure, or no report | `grader_infra_failure`, harness |
| timeout | `grader_timeout`, harness |

- The grader identity is the digest of the harness version and the dataset revision. A grade under another identity is not shown, as in 425. This is an exception to the architecture's rule that environment identity is part of the grader identity: the image differs for every case, so an identity that carried it would split every comparison. What stays checked is per replay. Each grade records its image id, and a replay whose recorded image id differs from the local image at grade time is graded `grader_infra_failure` with that detail, which drops the case and is counted in the report.
- Replays that are not `committed` are not graded. A config absence counts as a fail and a harness absence drops the case, as in 425.
- The harness overwrites a producer's edits to the set's test files before it runs them. The grade counts those files and the report shows the count. Tests the producer added elsewhere stay in the patch.

### D9 — The report
Status: decided

`sq benchmark report` dispatches on the case kind where `grade` does, before 425's check for its own grades. A public benchmark is reported by `report_public.py`, which reads replays and `PublicGrade` records and does not use 425's grade matrix: that matrix reads `ImplementationGrade` only and its row has no arm.

A row is a config identity (425 D13) and an arm. A case is compared when every row has a replay for every planned sample and every committed replay has a grade under the report's grader identity. A harness absence in any replay or grade of a case drops the case from every row. The report counts dropped and incomplete cases.

1. **Resolved.** Per row: mean per-case resolved fraction, cases n, samples k, config absences by kind, and edited test files.
2. **Paired comparison.** Every pair of rows, with each config's loop-on against loop-off pair listed first. Per pair: the mean paired difference in resolved fraction with its 95% bootstrap interval and verdict (`compare_pair`, 425 D14), and the mean paired difference in cost per case.
3. **Cost.** Per row: mean and total cost, cost per resolved case, and for a loop-on row the share spent on review. Cost per resolved case is total cost over resolved replays, and shows `no resolved case` when there is none.

- The report opens with one fixed line saying that public cases may be in training data and that differences are the result.
- No composite is computed.
- `--json` is kept, so the public report has a JSON form of the same model.

### D10 — Leak rules for a public case
Status: decided

- The architecture's rules stay: the producer has no GitHub credentials, and the store, which now holds the gold patch, is already a leak path.
- `LeakRuleSource` branches on `CaseKind.PUBLIC`. The code host owner and name come from the stored row's repository, and the distribution name from the case's `PublicQualification`. Nothing is read from squadron's checkout for the case, and no git command runs on `reference_sha`. A missing fact refuses at planning, before any producer runs: for public cases, `sq benchmark run` calls `LeakRuleSource.check_public_facts(case)` before it prints the bound, through a new member of `benchmark/run_services.py`'s `RunServices`. `LeakRuleSource` takes the `PublicCaseRecordStore` to read the row and the qualification.
- `GIT_OR_HOST` already reports any git, `gh`, fetch or URL that names the case's `<owner>/<repo>`, so no new rule is added for the repository. The same match is extended to the set's dataset path on Hugging Face.
- `OWN_PACKAGE` gains the download verbs (`pip download`, `pip wheel`, the same through `python -m pip`, and `uv run --with`) for the case's distribution, and a URL on the package index that names it. A fetch through `testbed` has no network to use (D5).
- `LEAK_RULES_VERSION` goes up.
- The fix pipeline needs an issue number. The number that ends the instance id is the upstream pull request, which holds the answer, so the runner does not pass it. It passes one constant, `PUBLIC_ISSUE_NUMBER`, defined in `public_runner.py`; the sandbox's repository has no issues of its own, and the issue text is the frozen file.
- The scan reads transcripts, so it cannot see a fetch made inside a script. A clean run stays "no leak detected".

### D11 — PM ruling (20261202): the producer never gets the Docker socket
Status: decided

The Project Manager ruled on 20261202:

- The producer never gets the Docker socket. No confinement setting names it.
- A host-side relay owned by squadron is the only holder of the socket. It runs only `testbed <command>`, against the current case's own container.

The design that follows from the ruling:

- The relay is a thread of the `sq benchmark run` process, started by `ContainerSandbox` on enter and stopped on exit. It is bound to one container when it starts and takes no container name from a request.
- It listens on a Unix socket, `testbed.sock` in the sandbox home, which the confinement lets the producer's commands read and write. The confinement sandbox still refuses every `AF_UNIX` connect (the Task 15 live run showed `Operation not permitted`), so `confine_producer` takes `unix_sockets` and writes the relay's socket, and only that, as `sandbox.network.allowUnixSockets`. A scratch run with that entry passed: the sympy path came back through the relay, and `docker ps` and a connect to the Docker socket stayed refused. A path longer than the platform's socket limit fails the enter before the bind.
- `testbed` is a Python script in the sandbox home's `bin`, whose shebang is the interpreter running `sq` (`sys.executable`). It sends its arguments and its current directory to the relay and returns the command's output and exit code. It has no other function. That interpreter and the wrapper are entry points passed to `confine_producer`, which runs them through `toolchain_paths`. `BenchmarkSandbox._confine_producer` becomes `confinement.confine_producer`, and the credential-and-tools part of its `producer_env` becomes `sandbox.producer_environment`; both sandboxes call the two.
- The relay accepts a request only when the directory is inside the tree. It then runs the command with `docker exec` in the matching container directory, with the set's environment activated.
- The command runs in the container as the leader of its own process group, and the relay learns its pid. A command that passes `benchmark.suite_timeout_s` is stopped and the wrapper exits non-zero with a message saying so. If the wrapper disconnects, the relay stops the command. Stopping is a second `docker exec` that kills the process group, because killing the `docker exec` client leaves the process running in the container. A connection that sends no complete request within `RELAY_REQUEST_TIMEOUT_S`, a constant in `testbed_relay.py`, is closed. All three are logged at WARNING.
- The relay joins argv with `shlex.join`, so each argument stays one word. It runs each command in a worker thread and sees a disconnect by polling the client socket. Its `docker exec` argv builder (`exec_argv`) is shared with the sandbox's own in-container commands.

## Implementation Details

### API Contracts

```
sq benchmark public-cases import --set NAME --count N --seed S [--repo OWNER/NAME ...]
sq benchmark public-cases show CASE_ID
sq benchmark run --set NAME --model ALIAS ... --max-cost USD
sq benchmark grade BENCHMARK_ID --max-cost USD
sq benchmark report BENCHMARK_ID
sq run fix-reviewed ISSUE [-p issue-file=PATH] [-p commit-to=current|target] [-p review-model=ALIAS] [-p max-revisions=N]
```

- `show` prints the repository, start commit, image, issue text and both test lists.
- `run`, `grade` and `report` keep their current options, except as D8 refuses.

### Database / Storage Schema

All are new optional sibling payloads in the metrology store, keyed on `ProjectId`, with no migration. The two public records and the `public_rows` sidecar kind are read and written by `PublicCaseRecordStore` in `metrology/public_case_store.py`, because `benchmark_store.py` (293 lines) and `grade_store.py` (297) are at the size limit.

| Record | Id | Key fields |
|---|---|---|
| `PublicQualification` | from instance id, row digest, image reference, harness version, environment identity digest | image id, dataset revision, distribution name, `outcome`, `rejection`, `detail`, case id when qualified, wall seconds |
| `PublicGrade` | from replay id and grader digest | resolved, test-list counts, edited test files, absence, harness version, image id, wall seconds |
| `ImplementationReplay` (extended) | unchanged; arm segment for `review_loop` | `arm`, `review_loop` |

## Integration Points

### Provides to Other Slices

- `fix-reviewed`, a production pipeline: a fix with a review loop.
- `ReplayArm` and `CaseKindRunner.arms`, which a later kind can use to leave its loop on.
- `ContainerSandbox`, for any later case kind whose environment is an image.

No slice in the plan consumes these yet.

### Consumes from Other Slices

- 421: sandbox root, scrubbed environment, orphan sweep, case and case-set records.
- 423: the `fix` step, the frozen issue file.
- 424: `replay_one`, runner registry, plan, bound, leak scan, pause answering.
- 425: the grade and report commands, paired statistics, content sidecars.
- A missing Docker daemon or `uv` is refused before the first pull or dispatch, naming what is missing.

## Success Criteria

### Functional Requirements

- [ ] `public-cases import` builds a set of N qualified cases from a seed, and the same seed gives the same cases.
- [ ] `public-cases show` prints a case's repository, start commit, issue text and both test lists.
- [ ] `sq run fix-reviewed` fixes an issue, reviews the fix and revises until the review passes or revisions run out, committing each revision. With `--producer-only` it stops at the fix commit with no review.
- [ ] `sq run fix` behaves as before.
- [ ] `sq benchmark run` on a public set records one replay per case, sample, config and arm, each with a diff, in a sandbox whose repository holds one commit.
- [ ] A confined producer can run the repository's tests through `testbed`, and cannot reach the Docker socket.
- [ ] `sq benchmark grade` writes a `PublicGrade` per committed replay from the harness's reports, with no model call.
- [ ] `sq benchmark report` shows resolved rate and cost per config and arm, paired differences with intervals, and cost per resolved case.

### Technical Requirements

- [ ] `ruff format`, `ruff check` and `pyright` pass with zero errors.
- [ ] Unit tests fake Docker and the harness through `ProcessRunner`. The harness report parser is tested on a real `report.json` and a real run summary from harness 5.0.2, kept as fixtures.
- [ ] One test marked live builds a real `ContainerSandbox` on a pulled image and runs a command through the relay.
- [ ] Fix and slice benchmarks produce the same plan, record ids and stored diffs as before this slice.
- [ ] `sq benchmark` reference docs and the fix pipeline docs cover the new commands and pipeline.
- [ ] The project has no `live` marker; a `live_docker` marker is added and deselected by default, as `real_history` is.
- [ ] The harness fixtures are captured from real harness 5.0.2 runs on the trial case and committed under `tests/benchmark/fixtures/public_harness/`; no harness output is invented.

### Integration Requirements

- [ ] A public benchmark runs end to end on at least two cases and two configs: import, run in both arms, grade, report.
- [ ] A rerun of each command after an interruption skips what is recorded.

### Verification Walkthrough

Run on 20261202 on an arm64 Mac with Docker 28.1.1 (the images are amd64 and run under emulation, so Docker prints a harmless platform warning) and a logged-in Claude Code CLI. Case ids and the benchmark id below are from that run; yours will differ, so use the ids your own steps print. Output lines of the form `Skipping unreadable metrology record: ...` come from old snapshot records in the user's store and are unrelated.

1. Import two cases. Limiting to one repository lets the images share layers.
   ```
   sq benchmark public-cases import --set swe-verified-demo --count 2 --seed 1 --repo sympy/sympy
   ```
   Actual output:
   ```
   75 candidates in seed order; import makes no model calls, bound $0.00
   sympy__sympy-14711: qualified case-5c0d8cd58bab8460 in 47s
   sympy__sympy-13031: qualified case-5f32e65584514a62 in 26s
   case set swe-verified-demo v1
   case-5c0d8cd58bab8460  sympy__sympy-14711
   case-5f32e65584514a62  sympy__sympy-13031
   ```
   Each image is about 3.9 GB on disk. Running the same command again prints the same lines (the per-candidate seconds are the recorded ones), pulls nothing and writes no new set version.
2. Show one case, using a case id that step 1 printed.
   ```
   sq benchmark public-cases show case-5c0d8cd58bab8460
   ```
   Prints `case`, `instance`, `repository` (`sympy/sympy`), `start commit`, `image`, `image id`, `distribution`, `dataset revision`, `harness: 5.0.2`, then the issue text and the two test lists.
3. Run both arms under two writers.
   ```
   sq benchmark run --set swe-verified-demo --model haiku --model sonnet --samples 1 \
     --max-cost 20 --max-cost-per-replay 2.50 --keep
   ```
   Actual output starts `pending 8 of 8 replays (0 already recorded)` and `bound: 8 × $2.50 per replay = $20.00, within run cap $20.00`, then one line per replay (`producer_only` and `review_loop`, with outcome, leak verdict and cost), the kept sandboxes' `tree:`, `home:` and `out:` paths, and `benchmark bench-98ab21c49f6e98d5: complete` with `outcomes: committed 6, no_commit 2`. The run took about 20 minutes and cost $0.89 in all. A `no_commit` replay is a config absence (the writer ended without a commit) and counts as a fail in the report. `run` needs Claude Code credentials that work from a scrubbed home; on a macOS host whose login is in the Keychain only, set `CLAUDE_CODE_OAUTH_TOKEN` first.
4. Inspect a kept sandbox: `git -C <tree> log --oneline --all` shows the harness's `SWE-bench` start commit and then the replay's commits (`fix: <summary>` for a producer-only replay; for a loop-on replay the fix commit and one `fix: revise after review` commit per revision), no tags, and `docker ps -a` lists no sandbox container.
5. Look at one loop-on replay.
   ```
   sq benchmark replay-show implreplay-98ab21c49f6e-5c0d8cd58bab-bd7677a0-s0-review_loop
   sq benchmark replay-show implreplay-98ab21c49f6e-5c0d8cd58bab-bd7677a0-s0-review_loop --diff
   ```
   The first prints the record: `arm: review_loop`, `reviewer: haiku-line-pass`, `reviews: 1`, `revisions: 0 of at most 2`, `final_verdict: PASS`, `review_cost_usd`, the outcome, the commit and the diff's digest. With `--diff` the command prints only the stored diff, which holds the fix and its tests and no review file.
6. Grade and report, with the benchmark id from step 3. Grading removes kept sandboxes: it sweeps orphaned ones first.
   ```
   sq benchmark grade bench-98ab21c49f6e98d5 --max-cost 1
   sq benchmark report bench-98ab21c49f6e98d5
   ```
   Grade prints `6 evaluations` and `bound: $0.00 (no model is called; run cap $1.00 is not spent)`, one line per grade, and `graded 6 replays: 5 resolved, 1 unresolved`. There are six evaluations, not eight: only a committed replay is graded, and two replays ended `no_commit`. The report opens with the training-data line, then the counts (`cases: 2 compared of 2 planned`), four rows (`haiku producer_only`, `haiku review_loop`, `sonnet producer_only`, `sonnet review_loop`) with resolved fraction, n, k, config absences and set test files edited, six pairs (each config's loop-on against loop-off first), each `too few cases (2)` since an interval needs five, and the cost table. A row with no resolved replay shows `no resolved case` for cost per resolved case.
7. Run `sq benchmark grade bench-98ab21c49f6e98d5 --max-cost 1` again and expect `nothing to grade`. Running the step 3 command again prints `pending 0 of 8 replays (8 already recorded)` and `bound: nothing to run`.
8. Run the reviewed fix pipeline in a scratch git repository that is not a cf project, on a branch, with the issue text in `issue.md` in a directory outside the repository.
   ```
   sq run fix-reviewed 1 -p issue-file=issue.md -p commit-to=current --io-dir <directory holding issue.md>
   ```
   Expect a fix commit and an uncommitted review file under `project-documents/user/reviews/`. In a second copy of the scratch repository, run the same command with `--producer-only` and expect a fix commit and no review file. Actual (scratch repository with a one-line bug in `calc.py`, a test and no remote): the pipeline completed with `fix-0: completed (PASS)` and `revise-code: completed`; the log held one `fix:` commit, and the untracked `project-documents/user/reviews/0-review.code.fix-0.md` (verdict PASS). The run also warned that the recipe review record was not written, since the repository has no remote or `metrology.project_id`; that is expected in a scratch repository. The `--producer-only` copy printed `producer-only: stopped after fix-0 (commit <sha>); skipped: revise-code`, made one `fix:` commit and created no `project-documents` directory.

### Test Cases

- Same seed and count twice → the same case ids, and no new set version. A larger count on the same set name → a new version holding the earlier cases plus new ones. A smaller count → a new version holding the first N.
- A candidate whose gold patch does not resolve → rejected with that reason, and the next candidate is tried.
- A candidate whose pull fails, and one whose pull times out → each rejected with its own reason, and the next candidate is tried.
- A candidate recorded by an earlier import → skipped with no pull. The same instance with a changed row → qualified again.
- The export fails or times out → import ends with an error naming it and writes no record.
- Candidates run out before the count is met → an error giving the qualified count and the rejections by reason, and no set written.
- A candidate whose container reports no editable distribution, or more than one → rejected with that reason.
- A changed dataset row for an instance → a new case id.
- A set mixing `public` and `fix` cases → planning refuses it. A set mixing `fix` and `slice` cases → planned as before.
- Image `HEAD` differs from `base_commit` in content → `environment_failed`, harness absence, and no staging directory, tree, container or lock is left.
- `docker cp` fails, `docker run` fails, or either times out → `environment_failed`, harness absence.
- A full disk while staged files are copied, and a relay socket path over the platform limit → each `environment_failed`, harness absence, and the run goes on to the next replay.
- A live sandbox's `.stage` directory during another process's sweep → left alone.
- Copied tree not clean after the rebuild (a case-only filename clash on the host filesystem) → `environment_failed`, harness absence.
- The repository already tracks `CLAUDE.md` or `AGENTS.md` → the candidate is rejected at import, and the tracked file is not overwritten.
- The instruction file and the wrapper are absent from the stored diff.
- A loop-on diff contains no file the reviewer wrote. A revision commit of `sq run fix-reviewed` outside a sandbox → stages no file under `REVIEWS_DIR`.
- `testbed` run from a subdirectory of the tree → the command runs in the matching container directory, and its exit code is returned.
- `testbed` run from a directory outside the tree → refused by the relay.
- A `testbed` command that passes the timeout → stopped, non-zero exit, a WARNING logged, and no process of the command left in the container. The same when the wrapper disconnects mid-command.
- A wrapper that connects and sends nothing → the relay closes the connection after the request timeout and logs a WARNING.
- A producer environment for a public sandbox → no `docker` on its `PATH` and no Docker variable.
- A command in the container that opens a network connection → fails.
- A sandbox that exits by exception → its container is removed. A labelled container with no directory and no lock → the sweep removes it.
- `docker rm` fails on exit → the tree and the lock stay, and a WARNING is logged.
- A sweep on a host with no `docker` → the directories are swept and a WARNING is logged.
- A case with no stored qualification for the current environment digest → the gold evaluation runs again and a new record is stored. When it resolves, the replay runs and its grade is not rejected for the image. When it does not, the case is dropped with that reason.
- A replay record written before this slice → reads as `producer_only` with no review loop.
- A producer-only replay's record id → identical to the id 424 computes.
- A loop-on run with two revision rounds → `cost_usd` and `turns` are the sum over the fix, both revisions and every review.
- A loop-on run whose review call fails after the fix commit → `review_failed`, harness absence.
- A loop-on run that reaches the per-replay cap in a revision → `cost_cap`, config absence, counted as a fail.
- A revision round that changes nothing → no commit, and the loop goes on. A round that changes files → one commit with the step's message.
- A transcript with a fetch of the case's repository on GitHub → `leaked`, rule `git_or_host`, not graded. The same for a fetch of the set's dataset on Hugging Face.
- A transcript with `pip download` of the case's distribution → `leaked`, rule `own_package`. The same for `python -m pip download` and for `uv run --with` naming it.
- A public case run through the production leak source → rules are built with no git call on `reference_sha`.
- The prompt of a public replay → does not contain the number that ends the instance id.
- Harness report with the patch not applied → `diff_apply_failed`. No report for an instance → `grader_infra_failure`. A harness timeout → `grader_timeout`. A harness subprocess that passes its overall bound → killed, and each instance without a report is `grader_timeout`.
- Grades of cases with different image ids → all shown under one grader identity. A replay graded on an image other than the one it ran on → `grader_infra_failure`.
- A replay whose diff edits one of the set's test files → the grade counts it and the report row shows it.
- `sq benchmark grade` on a public benchmark without `--max-cost` → refused. With `--review-model` → refused.
- `sq benchmark report` on a public benchmark with no 425 grades → prints the public report.
- A row with no resolved replay → cost per resolved case shows `no resolved case`.
- A `review` step with no slice in a directory that is not a cf project → runs. With a slice → still refused without cf. `sq run review`, whose slice is a pipeline param, without cf → refused before the first step.
- `tests/pipeline/test_context_forge_need.py`: the slice-less `review` case and the slice-less loop case → updated to expect no cf need.
- `tests/pipeline/steps/test_fix_step.py::test_known_keys` → updated to include `review`.
- Docker daemon not running → `import` and `run` refuse before any pull or dispatch.
- `checkout_branch(PRODUCER_BRANCH)` succeeds after the sandbox enters.
- Image `HEAD` differs from `base_commit` in content → the sandbox refuses (`git diff --raw` shows a line that is not a modified file with an unchanged blob id).
- A candidate rejected by a pull timeout → tried again by the next import.
- A sandbox left by a normal exit, with no `keep` → its container, tree, home, output directory and lock are all removed.
- A requalification during a run that ends `gold_timeout` or `harness_failed` → the case is dropped with that reason, no record is stored, a WARNING is logged, and the next import tries the candidate again.
- A confined producer cannot reach the Docker socket.
- A sandbox exit where the stage container is already gone (`docker rm -f` prints an error and exits 0) → the tree, home, output directory and lock are still removed.
- A gold evaluation when a container of an earlier killed gold run of the same instance remains → it is removed before the harness runs.
- A replay whose patch does not apply (`diff_apply_failed`) → the case is dropped from every row and counted as dropped.
- A mixed public and fix set with no configs → planning refuses it.
- A sandbox step that fails → one ERROR with the traceback names the step, and the error is re-raised.
- A sweep in one root leaves another root's containers.
- A review after a resume still diffs from the run's first head.
- A slice-less review in a pipeline with a `slice` param makes no cf call.

## Risk Assessment

### Technical Risks

- **The producer's confinement may block the wrapper's connection to the relay.** The relay's socket is in the sandbox home, which commands may read and write, but whether a confined command may connect to a Unix socket there is not known.
- **Disk and pull time.** One image was 4 GB on disk and took 25 minutes on today's link. Fifty cases across many repositories could need over 100 GB and many hours.
- **Compiled repositories under emulation** may be far slower than the pure-Python trial case.
- **The harness and dataset change shape between versions.** Version 5 moved the image name and evaluation script into the dataset rows.

### Mitigation Strategies

- The first implementation task proves a confined producer can run `testbed` over the relay's Unix socket before anything is built on it. If the connection is blocked, the slice stops for a design change. The Docker socket is not an option (D11).
- Import is resumable, prints time per case, and takes `--repo` to keep the sample to repositories that share layers.
- Qualification times every sampled case, so a case too slow for the timeout never enters the set.
- The harness version is pinned, rows are stored at import, and one module holds everything that knows the harness.

## Implementation Notes

### Development Approach

Suggested order:

1. Confinement check: a confined producer running `testbed` through the relay against the trial image.
2. The `fix` step's `review` key, the review step's cf rule and diff base, the `fix-revision` commit, and `fix-reviewed`. This is production pipeline work and stands alone.
3. Records and `CaseKind.PUBLIC`.
4. `public_harness.py` and the export script, with the real-report fixtures.
5. `ContainerSandbox`, the relay, `start_sha` on `ReplaySandbox`, and the container sweep.
6. Import and its commands.
7. Arms in the plan and record ids, `PublicCaseRunner`, usage over every round, loop-on classification, and the leak rules.
8. Grading, then the report.
9. Docs and the end-to-end walkthrough.

Relative effort: 4/5.

### Special Considerations

- Model spend is in `sq benchmark run` only, under the existing caps. At 50 cases, 2 configs, 2 arms and 1 sample that is 200 replays, run one after another.
