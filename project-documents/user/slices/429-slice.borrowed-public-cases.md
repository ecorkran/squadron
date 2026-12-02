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
status: not_started
turns: 45
promptTokens: 3830396
cachedTokens: 3675504
cacheWriteTokens: 154818
completionTokens: 51005
durationSeconds: 1993.9
costUsd: 5.253334
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 5.2533339
    completionTokens: 51005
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
- A container sandbox: the case's published image runs the repository's environment, and the producer works on a history-free copy of its tree on the host.
- An optional review on the `fix` step and a `fix-reviewed` pipeline, which is what the loop-on arm runs.
- A second arm in `sq benchmark run` for public sets, and the fields that record a loop-on replay.
- Grading through the set's own harness, a grade record, and a report table for the kind.
- One leak rule for fetches of the case's upstream repository.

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
- Docker with x86 emulation on the host. Confirmed on the PM's machine: Docker 28.1.1, Docker Desktop, `linux/amd64` containers run.
- `uv`, which runs the pinned harness in its own environment. Squadron takes no new Python dependency.
- Network access to Docker Hub and Hugging Face during `public-cases import`. A run and a grade need neither once the images are local.

### Interfaces Required

- `CaseKindRunner` and `register_case_runner` (424 D5), `ReplaySandbox`, `replay_one`, `build_plan`, `format_bound`.
- `BenchmarkCase`, `CaseSet`, the metrology store with content sidecars (425 D11) and diff sidecars.
- `ScrubbedEnvironment` and the Claude Code confinement (421, 424).
- `register_case_table` and `bootstrap_mean_interval` (425 D13, D14).
- `ProducerStep.producer_only_config` (424) and the `review` step with the `code` template.

## Architecture

### Component Structure

New modules in `squadron/benchmark/`:

| Module | Responsibility |
|---|---|
| `public_source.py` | `PublicCaseSource` protocol and its one implementation, `SweBenchVerified`: dataset name, the row fields it reads, the container working directory and the environment activation command. Every SWE-bench name is defined here once. |
| `public_harness.py` | Runs the pinned harness through `uv`: export rows, evaluate a predictions file, read per-instance reports. The only module that knows the harness's command line and report layout. |
| `public_import.py` | Seeded sampling, gold qualification, case and case-set building. |
| `container_sandbox.py` | `ContainerSandbox`, which satisfies `ReplaySandbox`. |
| `public_runner.py` | `PublicCaseRunner`, the `CaseKindRunner` for `CaseKind.PUBLIC`. |
| `public_grade.py` | Groups committed replays, writes predictions, calls the harness, writes `PublicGrade` records. |
| `report_public_table.py` | The report table registered for `CaseKind.PUBLIC`. |
| `leak_upstream.py` | The upstream-fetch leak rule. |

Elsewhere:

- `metrology/public_case_models.py`: `PublicCaseSource` record, `PublicQualification`, `PublicGrade`.
- `metrology/benchmark_replay_models.py`: `ReplayArm`, `ReviewLoopOutcome`, two optional fields on `ImplementationReplay`.
- `pipeline/steps/fix.py`, `pipeline/steps/review.py`, `data/pipelines/fix-reviewed.yaml` (D4).
- `cli/commands/benchmark_public_cases.py`, and an `--arm` option on `benchmark_run.py`.
- `data/benchmark/export_public_rows.py`: a short script that runs inside the harness's `uv` environment and writes the sampled rows as JSON. It is package data, not an importable squadron module.

Docker is driven through the existing `ProcessRunner` and the `docker` CLI. No Docker SDK is added.

### Data Flow

**Import.** `export_public_rows.py` writes the set's rows and the dataset revision → rows are ordered by a seeded hash and filtered → for each candidate, pull its image and run the harness on the gold patch → a candidate whose gold patch resolves becomes a `BenchmarkCase` with a `PublicCaseSource` record and its row stored as a content sidecar → the first `--count` qualified cases become a versioned `CaseSet`.

**Run.** For each case, sample, config and arm: `ContainerSandbox` builds the tree and starts the container → `PublicCaseRunner` runs `sq run fix-reviewed`, with `--producer-only` for the producer-only arm → `replay_one` scans transcripts, stores the diff from the sandbox's start commit and writes an `ImplementationReplay`.

**Grade.** Committed replays without a grade are grouped by (config, arm, sample) → each group's diffs become one predictions file → the harness evaluates it against a JSON file of the stored rows → each instance's report becomes a `PublicGrade`.

**Report.** `sq benchmark report` builds the public table from replays and grades.

### State Management

- The metrology store holds every record. Cases, replays and grades are resumable as they are for other kinds: a rerun skips what has a record.
- Sandboxes live under `benchmark_root()` as today. Each container is named after its sandbox id and labelled with it, and the orphan sweep removes a container whose sandbox lock is gone.
- Harness logs for a grade are kept under `benchmark_root()/public-grade/<benchmark id>/`, which the orphan sweep leaves alone.
- Images are never removed by squadron.

## Technical Decisions

### D1 — The trial passed, so the slice is designed
Status: decided

Run on the PM's arm64 Mac, 20261202, with the harness at 5.0.2 and the case `sympy__sympy-20590`:

| Step | Result |
|---|---|
| Pull the x86 image | 1.09 GB compressed, 3.99 GB on disk, 25 min. The time was the network link (about 0.7 MB/s), not emulation. |
| Harness on the gold patch | resolved, 26 s wall |
| Copy `/testbed` to the host | 110 MB, 1.5 s |
| Rebuild as a one-commit repository | clean `git status`, 1 commit, no tags |
| Run one test file in a container with the host tree mounted | 22 passed, 2.7 s wall |

- The images run acceptably. The trial covered one pure-Python repository. Repositories with compiled extensions were not tried; gold qualification at import (D3) measures every sampled case and rejects one that times out.
- Two facts from the trial shape D5. The image's `HEAD` is a harness commit on top of the dataset's `base_commit` that changes file modes only. The image's repository also holds later history: 58 commits not reachable from `HEAD`, and 75 tags.

### D2 — A `public` case kind on the existing case record
Status: decided

- `CaseKind.PUBLIC` is added. A public case is a `BenchmarkCase` with:
  - `project_id`: the canonical remote identity of the repository's GitHub URL, from `normalize_remote_url`.
  - `start_sha`: the row's `base_commit`.
  - `task_text`: the row's `problem_statement`, unchanged.
  - `reference_sha`: the sha256 of the stored row. The reference of a public case is the row (gold patch, test patch, test lists, image, evaluation script), not a commit. Only the public runner and grader read public cases, and neither runs git on this field.
  - `hidden_tests`, `hidden_fixtures`, `superseded_tests`, `excluded_tests`, `grader_commands`: empty. The set's test lists stay in the row. 428 removes the hidden fields, and this slice does not use them.
  - `provenance.source_ref`: the set name, instance id and dataset revision.
- Because `reference_sha` is in the case identity, a changed row makes a new case, as the architecture requires.
- A `PublicCaseSource` record per case holds the set name, dataset revision, instance id, repository, `base_commit`, image reference, the counts of the two test lists and the row's sidecar hash. The row itself is a content sidecar, because a `PASS_TO_PASS` list can run to hundreds of names and records stay coarse.
- A case set holds one kind. `public-cases import` builds public-only sets, and planning refuses a set that mixes `public` with another kind.
- Rejected: a separate record type for public cases. Case sets, plans, replay records and report inclusion all key on `BenchmarkCase`.

### D3 — Import: seeded sample, qualified by the gold patch
Status: decided

- `sq benchmark public-cases import --set NAME --count N --seed S [--repo OWNER/NAME ...]`.
- Candidates are ordered by sha256 of the seed and the instance id, so a sample is reproducible and grows without reshuffling. `--repo` limits candidates to those repositories. Images of one repository share most layers, so fewer repositories means much less to pull.
- Each candidate is qualified in order until N qualify: pull the image, run the harness on the gold patch, and record a `PublicQualification` (instance id, image id, harness version, outcome, reason, wall seconds). A candidate qualifies only if the gold patch resolves. A pull failure, a timeout or an unresolved gold patch rejects it with that reason.
- Import is resumable: a candidate with a qualification record under the same image id and harness version is not run again.
- Import makes no model call. Before the first pull it prints the candidate count and that the bound is $0.00, then the pull and evaluation time for each case as it finishes.
- The harness version is one constant, `PUBLIC_HARNESS_VERSION`, and the dataset revision is read at export and recorded. The grader later evaluates against the stored rows, not against the live dataset.
- Rejected: stratifying by repository or difficulty. The comparison is paired within a case, so the mix of cases does not bias it.

### D4 — The loop: an optional review on the `fix` step, and a `fix-reviewed` pipeline
Status: decided

The plan left open what the fix pipeline runs after the producer. Today it runs nothing: `fix.yaml` is one step, and `FixStepType.producer_only_config` says it has no review to strip.

- The `fix` step accepts an optional `review` key, shaped as `implement`'s is (`review: { template: code, model: ... }`). With it, the step expands to its current actions plus a review of the fix, placed as `implement` places its own. `producer_only_config` removes the key, which is the seam 424 built for this.
- A new built-in pipeline, `fix-reviewed`, is the `fix` step with `review`, followed by the `revise-code` loop that `implement.yaml` has: a revise dispatch fed by the review, then a review, until `review.pass`, accepting `review.concerns_or_better`, with `max-revisions` and `review-model` as params whose defaults match `implement.yaml`.
- `fix.yaml` is unchanged, so a production `sq run fix` still runs no review.
- Both arms run `fix-reviewed`. The producer-only arm adds `--producer-only`, which strips the review and skips the loop, so the two arms share one prompt and one pipeline.
- The review's diff base is the fix's start head, which `fix-context` already records. The review reads it when the run has one and the step names no slice and no diff.
- A `review` step that names no slice no longer requires Context Forge, because a public repository is not a cf project. A review with a slice still does.
- A loop that runs out of revisions pauses as `implement`'s does, and the benchmark answers the pause with 424's standing answer.
- Rejected: a loop built inside the benchmark. The architecture requires replays to run production pipelines, and a reviewed fix is useful outside the benchmark.

### D5 — The container sandbox
Status: decided

`ContainerSandbox` satisfies `ReplaySandbox`, so `replay_one` and the leak scan are unchanged apart from D6.

On enter:

1. Copy `/testbed` out of the case's image to the sandbox tree on the host. The copy keeps the installed build files, which git ignores.
2. Check that the image's `HEAD` and the case's `base_commit` differ in file modes only.
3. Replace the copied `.git` with a fresh repository holding one commit, the image's `HEAD`, fetched at depth 1, with the index rebuilt and the branch `benchmark-replay` checked out. Later history and tags are gone.
4. Check that `git status` is clean.
5. Start a container from the image with the tree mounted at `/testbed`, running until the sandbox exits.
6. Write the sandbox's instruction file and the `testbed` wrapper.

A failed check or step raises `SandboxError`, which `replay_one` already records as `environment_failed`, a harness absence. On exit the container is removed with the tree.

- **The producer runs on the host**, in the scrubbed environment, as for every other kind. It edits the mounted tree and runs git there.
- **The `testbed` wrapper** is a script in the sandbox home's `bin`. `testbed <command>` runs the command in the container, in the directory that matches the host's current directory, with the set's environment activated.
- **The instruction file** is `CLAUDE.md` and `AGENTS.md` in the tree, both listed in `.git/info/exclude` so the fix commit does not take them. It says that commands which import or test the project run through `testbed`, that editing and git run as normal, and that the project names no format, lint or type-check gate, so the gate is the tests for the area touched. It names no test file and no test command. `instruction_files()` already records its hash on the replay.
- **Environment identity** reuses `EnvironmentIdentity`: `lockfile_path` is the image reference and `lockfile_sha256` is the image id, because the image is what locks this environment. `interpreter_version` is the container's Python, `installer_version` the Docker server version, and `platform` the container platform with the host architecture.
- **Requalification** returns the stored `PublicQualification` for the case under the current image id and harness version, and runs the gold evaluation again when there is none.
- Rejected: installing the repository on the host. These projects pin old interpreters and system libraries, which is why the set ships images.
- Rejected: running the producer in the container. It needs squadron, the agent CLI and its login inside every image.
- Rejected: a host clone from GitHub as the tree. It lacks the compiled files the image's install left in `/testbed`.

### D6 — The diff is taken from the sandbox's start commit
Status: decided

- `ReplaySandbox` gains `start_sha`. `replay_one` diffs from it instead of from `case.start_sha`.
- For `BenchmarkSandbox` the two are equal, so fix and slice replays store the same diff as before.
- For `ContainerSandbox` it is the image's `HEAD`. The harness applies a prediction to that same commit in the same image, so the stored diff applies exactly.

### D7 — Arms, and how a loop-on replay is recorded
Status: decided

- `ReplayArm` has `producer_only` and `review_loop`. A `CaseKindRunner` declares the arms its kind has. Fix and slice runners declare `producer_only` alone, so every other replay still stops at the producer's commit.
- A plan's replays are case × sample × config × arm. The benchmark id formula is unchanged: arms follow from the case kind. `sq benchmark run --arm` limits an invocation to some arms as `--sample` limits samples, without changing the id.
- A `producer_only` replay keeps today's record id. A `review_loop` replay's id is the same id with an arm segment appended, so existing records and their grades are untouched.
- `ImplementationReplay` gains two optional fields, read as their defaults from older records:
  - `arm`, default `producer_only`.
  - `review_loop`, default `None`: reviewer alias and model, max revisions, reviews run, revisions run, the final verdict, and the review calls' cost.
- `cost_usd`, `turns` and `wall_seconds` cover the whole run in both arms. The per-replay cap applies to the whole run, as `--max-cost` already does.
- `diff` is the start commit to the final `HEAD`, so a loop-on diff includes every revision.
- Outcomes are classified as today, with one addition: `review_failed`, for a run whose fix committed but whose review call failed. It is a harness absence, since a reviewer outage says nothing about the writer.
- Every replay of one benchmark is expected to carry one reviewer. If an arm's replays span more than one, the report splits the row per reviewer and prints a warning, as 425 D13 does for prompt identity.

### D8 — Grading by the set's own harness
Status: decided

- `sq benchmark grade` on a public benchmark runs `public_grade.py` and nothing from 425's sandbox grader.
- One harness run per (config, arm, sample) group: a predictions file with one entry per committed replay, evaluated against a JSON dataset file written from the stored rows.
- The harness is invoked as a subprocess through `uv` with `PUBLIC_HARNESS_VERSION` pinned. Its worker count is a new config key, `benchmark.public_grade_workers`, and its per-instance timeout is `benchmark.suite_timeout_s`.
- Each instance's report becomes a `PublicGrade`: replay id, case, config, arm, sample, `resolved`, the passed and total counts of both test lists, absence, harness version, image id, wall seconds.

| Harness result | Grade |
|---|---|
| resolved | pass |
| patch applied, not resolved | fail |
| patch did not apply | `diff_apply_failed`, harness |
| infrastructure or ambiguous failure, or no report | `grader_infra_failure`, harness |
| timeout | `grader_timeout`, harness |

- The grader identity is the digest of the harness version, the dataset revision and the image id. A grade under another identity is not shown, as in 425.
- Grading makes no model call. The command prints the evaluation count and a $0.00 bound, and needs no cap flag for a public benchmark.
- Replays that are not `committed` are not graded. A config absence counts as a fail and a harness absence drops the case, as in 425.
- A producer's edits to the set's test files are overwritten by the harness before it runs them. Tests the producer added elsewhere stay in the patch.

### D9 — The report table
Status: decided

`report_public_table.py` registers for `CaseKind.PUBLIC`. A row is a config identity (425 D13) and an arm. Case inclusion follows 425 D13.

1. **Resolved.** Per row: mean per-case resolved fraction, cases n, samples k, config absences by kind. A reference line gives the gold patch's count.
2. **Paired comparison.** Every pair of rows, with each config's loop-on against loop-off pair listed first. Per pair: the mean paired difference in resolved fraction with its 95% bootstrap interval and verdict (425 D14), and the mean paired difference in cost per case with its interval from the same function.
3. **Cost.** Per row: mean and total cost, cost per resolved case, turns, wall time, and for a loop-on row the share spent on review. Cost per resolved case is total cost over resolved replays, and shows `no resolved case` when there is none.

- The table opens with one fixed line saying that public cases may be in training data and that differences are the result.
- The checks and review-findings sections state that public cases are not graded on them.
- No composite is computed.

### D10 — Leak rule for the upstream repository
Status: decided

- The architecture's rules stay: the producer has no GitHub credentials, and the store, which now holds the gold patch, is already a leak path.
- A public repository needs no credentials to read, so one rule is added, `LeakRule.UPSTREAM`: a tool call, shell or web, that names the case's repository on a code host, or the set's dataset on Hugging Face. The host patterns are defined once in `leak_upstream.py`, and `LEAK_RULES_VERSION` goes up.
- The fix pipeline needs an issue number. The runner passes the number that ends the instance id. That number identifies the upstream pull request, which is why the rule exists.
- The scan reads transcripts, so it cannot see a fetch made inside a script. A clean run stays "no leak detected".

### Technology Choices

- **SWE-bench Verified** with the `swebench` harness, pinned. It is the set the plan names: 500 human-checked cases, each with an image, an evaluation script and test lists in its row.
- **`uv run --with`** for the harness. Its dependencies (dataset and Docker libraries) stay out of squadron's environment.
- **The `docker` CLI** through `ProcessRunner`, which tests already fake.

### Patterns and Conventions

- Every SWE-bench field name, path and command lives in `public_source.py` or `public_harness.py`. No other module names one.
- Each new failure is a named enum value with a detail string, logged at WARNING or above where it is raised.
- New source files stay near 300 lines.

## Implementation Details

### API Contracts

```
sq benchmark public-cases import --set NAME --count N --seed S [--repo OWNER/NAME ...]
sq benchmark public-cases list [--set NAME]
sq benchmark public-cases show CASE_ID
sq benchmark run --set NAME --model ALIAS ... --max-cost USD [--arm producer-only|review-loop ...]
sq benchmark grade BENCHMARK_ID
sq benchmark report BENCHMARK_ID
sq run fix-reviewed ISSUE [-p review-model=ALIAS] [-p max-revisions=N]
```

- `list` prints each case's id, instance id, repository and qualification time. `show` prints the repository, start commit, image, issue text and both test lists.
- `run`, `grade` and `report` keep their current options. `--arm` on a set whose kind lacks that arm is refused.

### Database / Storage Schema

All are new optional sibling payloads in the metrology store, keyed on `ProjectId`, with no migration.

| Record | Id | Key fields |
|---|---|---|
| `PublicCaseSource` | from the case id | set name, dataset revision, instance id, repository, base commit, image reference, test-list counts, row sidecar hash |
| `PublicQualification` | from instance id, image id, harness version | outcome, rejection reason, case id when qualified, wall seconds |
| `PublicGrade` | from replay id and grader digest | resolved, test-list counts, absence, harness version, image id, wall seconds |
| `ImplementationReplay` (extended) | unchanged; arm segment for `review_loop` | `arm`, `review_loop` |

## Integration Points

### Provides to Other Slices

- `fix-reviewed`, a production pipeline: a fix with a review loop.
- `ReplayArm` and `CaseKindRunner.arms`, which a later kind can use to leave its loop on.
- `ContainerSandbox`, for any later case kind whose environment is an image.
- `PublicGrade` records, which 433's answers table can read.

### Consumes from Other Slices

- 421: sandbox root, scrubbed environment, orphan sweep, case and case-set records.
- 423: the `fix` step, `fix-context`'s start head, the frozen issue file.
- 424: `replay_one`, runner registry, plan, bound, leak scan, pause answering.
- 425: grade command dispatch, report registry, paired statistics, content sidecars.
- A missing Docker daemon or `uv` is refused before the first pull or dispatch, naming what is missing.

## Success Criteria

### Functional Requirements

- [ ] `public-cases import` builds a set of N qualified cases from a seed, and the same seed gives the same cases.
- [ ] `public-cases show` prints a case's repository, start commit, issue text and both test lists.
- [ ] `sq run fix-reviewed` fixes an issue, reviews the fix and revises until the review passes or revisions run out. With `--producer-only` it stops at the fix commit with no review.
- [ ] `sq run fix` behaves as before.
- [ ] `sq benchmark run` on a public set records one replay per case, sample, config and arm, each with a diff, in a sandbox whose repository holds one commit.
- [ ] A producer in the sandbox can run the repository's tests through `testbed`.
- [ ] `sq benchmark grade` writes a `PublicGrade` per committed replay from the harness's reports, with no model call.
- [ ] `sq benchmark report` shows resolved rate and cost per config and arm, paired differences with intervals, and cost per resolved case.

### Technical Requirements

- [ ] `ruff format`, `ruff check` and `pyright` pass with zero errors.
- [ ] Unit tests fake Docker and the harness through `ProcessRunner`. The harness report parser is tested on a real `report.json` and a real run summary from harness 5.0.2, kept as fixtures.
- [ ] One test marked live builds a real `ContainerSandbox` on a pulled image.
- [ ] Fix and slice benchmarks produce the same plan, record ids and stored diffs as before this slice.
- [ ] `sq benchmark` reference docs and the fix pipeline docs cover the new commands and pipeline.

### Integration Requirements

- [ ] A public benchmark runs end to end on at least two cases and two configs: import, run in both arms, grade, report.
- [ ] A rerun of each command after an interruption skips what is recorded.

### Verification Walkthrough

None of the commands below exist yet except `run`, `grade` and `report`.

1. Import two cases. The trial image for `sympy__sympy-20590` is already on this machine, so limiting to sympy keeps the pull short.
   ```
   sq benchmark public-cases import --set swe-verified-demo --count 2 --seed 1 --repo sympy/sympy
   sq benchmark public-cases list --set swe-verified-demo
   ```
   Expect a $0.00 bound, a pull and gold evaluation per candidate, and two cases listed.
2. Show one case, using a case id that `list` printed.
   ```
   sq benchmark public-cases show <case id>
   ```
   Expect the repository, start commit, image, issue text, and the two test lists.
3. Run both arms under two writers.
   ```
   sq benchmark run --set swe-verified-demo --model haiku --model sonnet --samples 1 \
     --max-cost 20 --max-cost-per-replay 2.50 --keep
   ```
   Expect a stated bound over 8 replays (2 cases × 2 models × 2 arms), then 8 records. The command prints the benchmark id.
4. Inspect a kept sandbox: `git -C <tree> log --oneline --all` shows the start commit plus the replay's commits and no tags, and `docker ps` shows no container left after the run.
5. Look at one loop-on replay.
   ```
   sq benchmark replay-show <replay id> --diff
   ```
   Expect the arm, the reviewer, reviews and revisions run, the final verdict, and the diff.
6. Grade and report, with the benchmark id from step 3.
   ```
   sq benchmark grade <benchmark id>
   sq benchmark report <benchmark id>
   ```
   Expect a $0.00 bound and 8 evaluations, then a table with four rows (two models × two arms), the training-data line, and `too few cases (2)` for each pair, since an interval needs five.
7. Run `sq benchmark grade <benchmark id>` again and expect nothing to evaluate.
8. Run the reviewed fix pipeline in a scratch repository with an issue file, then again with `--producer-only`, and confirm that only the first run wrote a review.

### Test Cases

- Same seed and count twice → the same case ids. A larger count → the earlier cases plus new ones.
- A candidate whose gold patch does not resolve → rejected with that reason, and the next candidate is tried.
- A changed dataset row for an instance → a new case id.
- A set mixing `public` and `fix` cases → planning refuses it.
- Image `HEAD` differs from `base_commit` in content → `environment_failed`, harness absence.
- Copied tree not clean after the rebuild (a case-only filename clash on the host filesystem) → `environment_failed`, harness absence.
- The repository already tracks `CLAUDE.md` or `AGENTS.md` → `environment_failed`, harness absence, and the tracked file is not overwritten.
- The instruction file and the wrapper are absent from the stored diff.
- `testbed` run from a subdirectory of the tree → the command runs in the matching container directory, and its exit code is returned.
- A sandbox that exits by exception → its container is removed. A container whose lock is gone → the sweep removes it.
- `--arm review-loop` on a fix-case set → refused.
- A replay record written before this slice → reads as `producer_only` with no review loop.
- A producer-only replay's record id → identical to the id 424 computes.
- A loop-on run whose review call fails after the fix commit → `review_failed`, harness absence.
- A loop-on run that reaches the per-replay cap in a revision → `cost_cap`, config absence, counted as a fail.
- A transcript with a fetch of the case's repository on GitHub → `leaked`, rule `upstream`, not graded.
- Harness report with the patch not applied → `diff_apply_failed`. No report for an instance → `grader_infra_failure`.
- A row with no resolved replay → cost per resolved case shows `no resolved case`.
- A `review` step with no slice in a directory that is not a cf project → runs. With a slice → still refused without cf.
- Docker daemon not running → `import` and `run` refuse before any pull or dispatch.

## Risk Assessment

### Technical Risks

- **The producer's confinement may block `docker exec`.** The wrapper needs the Docker socket, which is under the real home that the confinement denies.
- **Disk and pull time.** One image was 4 GB on disk and took 25 minutes on today's link. Fifty cases across many repositories could need over 100 GB and many hours.
- **Compiled repositories under emulation** may be far slower than the pure-Python trial case.
- **The harness and dataset change shape between versions.** Version 5 moved the image name and evaluation script into the dataset rows.

### Mitigation Strategies

- The first implementation task proves a confined producer can run `testbed` before anything is built on it. If it cannot, the socket path is added to the confinement's allowed paths for public sandboxes only.
- Import is resumable, prints time per case, and takes `--repo` to keep the sample to repositories that share layers.
- Gold qualification times every sampled case, so a case too slow for the timeout never enters the set.
- The harness version is pinned, rows are stored at import, and two modules hold everything that knows the harness.

## Implementation Notes

### Development Approach

Suggested order:

1. Confinement check: a confined producer running a `docker exec` wrapper against the trial image.
2. The `fix` step's `review` key, the review step's cf rule, and `fix-reviewed`. This is production pipeline work and stands alone.
3. Records and `CaseKind.PUBLIC`.
4. `public_source.py`, `public_harness.py` and the export script, with the real-report fixtures.
5. Import and its commands.
6. `ContainerSandbox`, `start_sha` on `ReplaySandbox`, and the container sweep.
7. Arms in the plan and record ids, `PublicCaseRunner`, loop-on classification, and the leak rule.
8. Grading, then the report table.
9. Docs and the end-to-end walkthrough.

Relative effort: 4/5.

### Special Considerations

- The container runs model-written code with the tree mounted read-write and default networking. That is the trust level replays already run at (architecture, Containment). Only the tree is mounted.
- The trial's image and nothing else from the trial remain on the machine.
- Model spend is in `sq benchmark run` only, under the existing caps. At 50 cases, 2 configs, 2 arms and 1 sample that is 200 replays, run one after another.
