---
docType: review
layer: project
reviewType: slice
slice: borrowed-public-cases
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/429-slice.borrowed-public-cases.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261202
dateUpdated: 20261202
reviewedSha: 33b7cc3a4d68de6c7ca894c87317efc31b98bd92
reviewedBlob: 8886d1a346bc257d4a7686596c2fb2996811a017
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 64
injected:
  - key: input
    path: "project-documents/user/slices/429-slice.borrowed-public-cases.md"
    chars: 43770
    sha256: 8ffec25aaa6ffe36a83357866c557c253ea5ce89f3a58db29a067f1406a4b22b
    whole: true
  - key: against
    path: "project-documents/user/architecture/420-arch.model-benchmark.md"
    chars: 35942
    sha256: 05ab78ac9a6210fe0b237051eb22ad759365c1ec7dc0937e17518dec44b6bc16
    whole: true
filesRead:
  - "src/squadron/benchmark/sandbox.py"
  - "src/squadron/replay/history_free_sandbox.py"
  - "src/squadron/benchmark/case_runners.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/metrology/benchmark_models.py"
  - "src/squadron/metrology/benchmark_replay_models.py"
  - "src/squadron/metrology/benchmark_environment.py"
  - "src/squadron/metrology/benchmark_replay_enums.py"
  - "src/squadron/pipeline/steps/fix.py"
  - "src/squadron/pipeline/producer_only.py"
  - "src/squadron/benchmark/confinement.py"
  - "src/squadron/benchmark/replay_one.py"
  - "src/squadron/benchmark/replay_records.py"
  - "src/squadron/benchmark/bench_plan.py"
  - "src/squadron/benchmark/production_deps.py"
  - "src/squadron/replay/sandbox.py"
  - "src/squadron/benchmark/scrubbed_env.py"
  - "src/squadron/data/pipelines/fix.yaml"
  - "src/squadron/data/pipelines/implement.yaml"
  - "src/squadron/pipeline/steps/review.py"
  - "src/squadron/pipeline/commit_plan.py"
  - "src/squadron/pipeline/fix_commit.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/benchmark/leak_rule_source.py"
  - "tests/pipeline/test_context_forge_need.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "src/squadron/metrology/store.py"
  - "src/squadron/pipeline/executor.py"
searches:
  - "grep class CaseKind|class ReplayArm|class ProducerOutcome|RUN_START_HEAD|^REVIEWS_DIR|def normalize_remote_url|def bootstrap_mean_interval|producer_only_config|class CommitSubject|LEAK_RULES_VERSION|class HistoryFreeSandbox|class EnvironmentIdentity|def instruction_files|public_pull_timeout_s|suite_timeo\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files squadron/benchmark/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files **/*{slice,429,428,425}*.md in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "list_files src/squadron/benchmark/{replay_records,bench_plan,leak_rule_source,leak_rules,leak_git_package,production_deps,qualify,instruction_files,scrubbed_env,fix_case_candidate,paired_stats,transcripts}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/cli/commands/benchmark*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/data/**/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep def qualification_for|environment in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/qualify.py"
  - "grep def fix_commit_plan|REVIEWS_DIR|diff base|merge.base|no diff|missing|RUN_START_HEAD|start_head|def run|slice.*required|needs a slice in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep \"--producer-only\"|\"--sample\"|\"--samples\"|\"--keep\"|\"--max-cost-per-replay\"|\"--diff\"|\"--arm\"|\"--io-dir\"|\"--repo\"|\"--count\"|\"--seed\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep diff|slice|cf|reviews_dir|save in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep def changed_paths|status|ls-files|--porcelain|untracked|others in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/fix_git.py"
  - "grep class StepTarget|def filename_stem|REVIEWS_DIR|project-documents|reviews in /Users/manta/source/repos/manta/squadron/src/squadron/review/save_target.py"
  - "grep GIT_OR_HOST|OWN_PACKAGE|PATH|def |LEAK_RULES|rules_version|class LeakRules|pip|download|wheel in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/leak_rules.py"
  - "grep GIT_OR_HOST|OWN_PACKAGE|pip|download|wheel|def |github|owner|host in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/leak_git_package.py"
  - "grep project_id in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_store.py"
  - "grep def derive_project_id|def normalize_remote_url|class ProjectId in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep list_cases\\(|list_fix_qualifications\\(|list_slice_qualifications\\(|def get_case|def get_case_set|def case_set in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def checkout_branch|def requalify|def producer_env|def resume\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep CaseKind\\.|ProducerOutcome\\)|for outcome in ProducerOutcome|set\\(ProducerOutcome|len\\(ProducerOutcome|in ProducerOutcome in /Users/manta/source/repos/manta/squadron/tests"
  - "grep test_known_keys|context_forge|needs_context_forge in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def test_known_keys|needs_context_forge|def test_.*(slice|cf).*|list\\(CaseKind\\)|set\\(CaseKind|list\\(ProducerOutcome\\)|set\\(ProducerOutcome|len\\(list\\(ProducerOutcome|ProducerOutcome\\)\\)|_ABSENCE|action_results|prior_round_results in /Users/manta/source/repos/manta/squadron/tests"
  - "grep MIN_|minimum|too few cases|def bootstrap_mean_interval|BOOTSTRAP|seed in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/paired_stats.py"
  - "grep def run\\(|timeout in /Users/manta/source/repos/manta/squadron/src/squadron/core/process_runner.py"
  - "grep BENCHMARK_INSTALL_TIMEOUT_KEY|BENCHMARK_SUITE_TIMEOUT_KEY|\"benchmark\\.(install|suite)_timeout_s\"|benchmark\\.install_timeout_s|benchmark\\.suite_timeout_s in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep markers|live|pyright|\\[tool\\.pyright\\]|typeCheckingMode in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep record|metrology|write_|store in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_recipe.py"
  - "grep def record_context|record_sink|RecipeSinkMissingError|def recipe_record_sink|project_id in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep recipe_sink|RecipeRecordSink|def resolve_store_dir|record_sink in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/user/**/*model-benchmark*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/slices/42[5-9]-*.md in /Users/manta/source/repos/manta/squadron"
  - "grep review-model|review-cost|--keep|--max-cost|def grade|def report|case_kind|CaseKind in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_grade.py"
  - "grep 429|428|borrowed|public in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep \\*\\*\\((421|423|424|425|428|426|427)\\)\\*\\*|\\(42[1-8]\\) |\\[[ x]\\] \\*\\*\\((421|423|424|425|428)\\) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep def execute_pipeline|resume|def _run_pipeline|execute_pipeline\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
sectionsInDocument: 42
sectionsCovered: 42
effort: xhigh
turns: 65
promptTokens: 5350724
cachedTokens: 5050983
cacheWriteTokens: 299689
completionTokens: 191130
durationSeconds: 929.9
costUsd: 0.874043
costBasis: provider
runId: run-20261202-p4-b65b6bfe
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: fail
    category: containment
    summary: "The producer can reach the Docker socket, so the D11 guarantee is neither enforced nor tested"
    location: "src/squadron/benchmark/scrubbed_env.py:193"
  - id: F002
    severity: concern
    category: containment
    summary: "Copying \"every staged file the tree lacks\" can import the later history"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:218"
  - id: F003
    severity: concern
    category: accuracy
    summary: "`checked()` takes no timeout, so the 4 GB `docker cp` is killed at 120 seconds"
    location: "src/squadron/replay/history_free_sandbox.py:49-52"
  - id: F004
    severity: concern
    category: architecture
    summary: "Requalification compares image and harness only, against the architecture's environment-identity rule"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:231"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F005
    severity: concern
    category: architecture
    summary: "The grader identity leaves out the environment the architecture says it must carry"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:272"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F006
    severity: concern
    category: architecture
    summary: "A patch that does not apply is a harness absence, against the architecture's config-caused rule"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:268"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F007
    severity: concern
    category: accuracy
    summary: "`RUN_START_HEAD` is re-recorded on every invocation, so a review after a resume reads an empty range"
    location: "src/squadron/pipeline/executor.py:611-612"
  - id: F008
    severity: concern
    category: accuracy
    summary: "The no-change rule fails in production: a revision commit stages the review file the previous round wrote"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:199"
  - id: F009
    severity: concern
    category: integration
    summary: "Recipe reviewers do not fit the loop-on record, and later review calls' effort is not recorded"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:249"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F010
    severity: concern
    category: error-handling
    summary: "A missing image or a stopped daemon turns every replay into an absence that nothing reports"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:224"
  - id: F011
    severity: concern
    category: error-handling
    summary: "The harness subprocess has no overall timeout, and a process timeout has no grade row"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:261"
  - id: F012
    severity: concern
    category: state-recovery
    summary: "A grade interrupted partway repeats its whole group"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:262"
  - id: F013
    severity: concern
    category: state-recovery
    summary: "The sweep's \"lock is gone\" condition is wrong, and the staging directory and sweep changes are under-specified"
    location: "src/squadron/replay/sandbox.py:211-212"
  - id: F014
    severity: concern
    category: proportionality
    summary: "Every replay copies the whole image directory again"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:215"
  - id: F015
    severity: concern
    category: integration
    summary: "The branch is created twice, so every public replay fails on the second checkout"
    location: "src/squadron/benchmark/case_runners.py:208"
  - id: F016
    severity: concern
    category: proportionality
    summary: "`ContainerSandbox` and `PublicCaseRunner` duplicate existing classes and omit a confinement step"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:96"
  - id: F017
    severity: concern
    category: error-handling
    summary: "The relay's failure modes are not enumerated"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:315"
  - id: F018
    severity: concern
    category: error-handling
    summary: "Timeouts on `docker exec` do not stop the process inside the container"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:315"
  - id: F019
    severity: concern
    category: integration
    summary: "`_usage` changes cost and cap for existing fix and slice replays, outside the success criteria"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:250"
  - id: F020
    severity: concern
    category: proportionality
    summary: "Several mechanisms are heavier than the slice needs"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:495"
  - id: F021
    severity: concern
    category: proportionality
    summary: "Prose repeats the Test Cases section and narrates the superseded D11 design"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:302"
  - id: F022
    severity: note
    category: accuracy
    summary: "The file table omits `leak_scan.py`, where `LEAK_RULES_VERSION` is defined"
    location: "src/squadron/benchmark/leak_scan.py:35"
  - id: F023
    severity: note
    category: accuracy
    summary: "428 is a prerequisite here but not in the plan's dependency list"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:11"
  - id: F024
    severity: note
    category: accuracy
    summary: "The verdict and seed come from `compare_pair`, not `bootstrap_mean_interval`"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:284"
  - id: F025
    severity: note
    category: accuracy
    summary: "`live` is not a registered pytest marker"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:391"
  - id: F026
    severity: note
    category: under-specification
    summary: "`benchmark.public_pull_timeout_s` has no stated default"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:123"
  - id: F027
    severity: note
    category: integration
    summary: "`--repo` means a path in the other benchmark commands but `OWNER/NAME` here"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:177"
  - id: F028
    severity: note
    category: architecture
    summary: "The export script names SWE-bench fields outside the two modules the design allows"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:105"
  - id: F029
    severity: note
    category: integration
    summary: "The records of recipe reviews inside a sandboxed run have no stated destination"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:135"
  - id: F030
    severity: note
    category: under-specification
    summary: "Public cases' `project_id` is the upstream repository, and the record key is not named"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:347"
  - id: F031
    severity: note
    category: under-specification
    summary: "`uv` needs the package index on first use"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:77"
  - id: F032
    severity: pass
    category: accuracy
    summary: "Walkthrough flags and the test updates named for the `review` step match the code"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:404-437"
  - id: F033
    severity: pass
    category: accuracy
    summary: "The replay-side claims about existing code hold"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:127"
---

# Review: slice — slice 429

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] The producer can reach the Docker socket, so the D11 guarantee is neither enforced nor tested

Line 226 says the producer's PATH is the sandbox `bin` plus the system directories and that `docker` is not on it. Line 383 makes "cannot reach the Docker socket" a success criterion. The code puts `SYSTEM_PATH_DIRS` (`/usr/bin`, `/bin`, `/usr/sbin`, `/sbin`; scrubbed_env.py:22) on the producer's PATH, and `/usr/bin/curl` is in those directories. `confinement_settings` (confinement.py:83-102) sets read and write rules for paths and no Unix-socket rule. Unless the OS sandbox blocks that connect, which line 488 lists as unknown, a producer command can run `curl --unix-socket <docker socket>` and mount any host path, including the store that holds the gold patch. Test line 458 checks only PATH and the environment, so that breach would pass it. This does not reopen the PM's ruling. It says the mechanism does not enforce the ruling. Establish that a confined producer command cannot connect to the Docker socket on the target platform, then add a test that checks the connection itself.

### [CONCERN] Copying "every staged file the tree lacks" can import the later history

The staged repository is the image's whole working directory, `.git` included, and line 157 says it holds 58 commits that are not reachable from `HEAD`, plus 75 tags. The tree's `.git` holds only the start commit, fetched at depth 1 (history_free_sandbox.py:153-157). Read literally, step 5 copies later objects, refs and tags into the tree. Step 6's `git status` does not inspect `.git`, so nothing catches it, and line 217 promises no later history. State that the copy takes only git-ignored paths and never `.git`, and add a test that after enter `git log --all` and `git for-each-ref` list only the start commit.

### [CONCERN] `checked()` takes no timeout, so the 4 GB `docker cp` is killed at 120 seconds

Line 224 says every docker call goes through `HistoryFreeSandbox.checked` under `install_timeout_s`, and `docker pull` under `public_pull_timeout_s`. `checked(*argv, cwd)` has no timeout parameter. It calls `run_command`, which passes the module constant `SANDBOX_COMMAND_TIMEOUT_SECONDS = 120` (lines 34, 49-52, 125-131). Any `docker cp` of the image directory that runs past 120 seconds raises `SandboxError`, and `replay_one` records `environment_failed` (replay_one.py:246-247). Every replay would fail this way. Give `checked` a timeout parameter with the existing default, and state it in D5.

### [CONCERN] Requalification compares image and harness only, against the architecture's environment-identity rule

Line 231 reuses a stored qualification when the image id and harness version match. Architecture line 90 requires a qualification to name the environment identity it ran under, and requires a run to re-qualify a case whose environment identity differs. Line 230 defines that identity as language, lockfile hash, interpreter version, Docker server version, platform and scrub version (metrology/benchmark_environment.py:19-45). A Docker upgrade or a different interpreter would therefore reuse a qualification the architecture says must be redone. The existing path compares the full identity digest (benchmark/qualify.py:23-35), and the 422 plan entry says the same. Store the `EnvironmentIdentity` on `PublicQualification`, which line 351 omits, and compare its digest.

### [CONCERN] The grader identity leaves out the environment the architecture says it must carry

Line 272 defines the grader identity as the harness version and dataset revision, and leaves out the image because "it differs for every case". Architecture line 151 says environment identity is part of the grader identity, and the 20261202 amendment (line 69) says the environment identity names the image. Line 272 handles a mismatched image per grade, but the report then pools grades from different images under one identity, and test line 474 requires that. Either carry the image id in the grader identity, or raise the departure with the PM.

### [CONCERN] A patch that does not apply is a harness absence, against the architecture's config-caused rule

Line 268 records `diff_apply_failed` as a harness absence, which drops the case from every config. Architecture line 107 makes a config-caused failure a fail for that config, and lists the harness causes as environment resolution, grader timeout and leak. A producer's unusable diff is config-caused, so a config that emits unusable diffs is never charged for them. Classify it as a config fail, or state which harness fault would make it a harness absence, and test that case.

### [CONCERN] `RUN_START_HEAD` is re-recorded on every invocation, so a review after a resume reads an empty range

Line 200 says `RUN_START_HEAD` is "recorded when the run starts". The executor writes it on every `execute_pipeline` call (executor.py:611-612). A resume reaches `execute_pipeline` through `_run_pipeline` with a run id (cli/commands/run.py:439). A review after a resume would therefore take the current HEAD, which already includes the fix and the revisions, as its base. The review finds nothing reviewable and refuses (pipeline/actions/review.py:533-540), so the replay becomes a harness absence (line 252). This only happens when a resumed run reviews again, for example a production resume that continues revising after the checkpoint. Record the start head once in run state, and say so in D4.

### [CONCERN] The no-change rule fails in production: a revision commit stages the review file the previous round wrote

Line 199 says a round that changed nothing makes no commit. In production each round's review saves its file under `project-documents/user/reviews/` (pipeline/actions/review.py:798, `REVIEWS_DIR`), after that round's commit. The next `FIX_REVISION` commit stages every changed path, and untracked files count (pipeline/fix_git.py:26-27), so it commits the review file even when the revision changed nothing. Only the benchmark's `.git/info/exclude` (line 229) makes test line 468 pass. Also, `fix_commit_plan` refuses an empty change set (pipeline/fix_commit.py:110-111), so `FIX_REVISION` needs its own planner, which the design does not mention. Decide whether revision commits carry review files. If not, exclude the reviews directory from their staging and give them their own no-change path.

### [CONCERN] Recipe reviewers do not fit the loop-on record, and later review calls' effort is not recorded

The default `review-model` is copied from `implement.yaml` (line 197; src/squadron/data/pipelines/implement.yaml:8). That value is `haiku-line-pass`, a recipe with two reviewers, `haiku-xhigh` and `haiku` (src/squadron/data/recipes/haiku-line-pass.yaml:2). A loop-on replay therefore makes at least two review calls at different efforts. `review_loop` holds one reviewer alias, one effort and one prompt identity, all taken from the first call. The later stage's effort is not recorded, but architecture line 22 requires every run to record the effort it actually sent. Record each review stage's reviewer, effort and prompt identity.

### [CONCERN] A missing image or a stopped daemon turns every replay into an absence that nothing reports

Line 224 says a run whose image is not local fails at enter. `replay_one` records an enter failure as `environment_failed`, a harness absence (replay_one.py:246-247), and line 281 drops the case from every row. A run on a machine without the images, or a daemon that stops mid-run, therefore finishes with every case dropped and no error. Only a daemon that is down before the first dispatch is refused (line 372, test line 482). Check each case's image locally before any dispatch and refuse, naming the missing images. State what a daemon outage mid-run does.

### [CONCERN] The harness subprocess has no overall timeout, and a process timeout has no grade row

Line 261 passes `benchmark.suite_timeout_s` as the harness's per-instance timeout. `ProcessRunner.run` requires its own timeout (core/process_runner.py:76-81), and the design sets none for the whole harness process. A hung harness, such as a stuck image build, blocks the grade indefinitely, or raises `ProcessTimedOutError`, which no row of the table (lines 264-270) names. Give the process an overall bound, and map its timeout to an explicit grade.

### [CONCERN] A grade interrupted partway repeats its whole group

Lines 260-262 evaluate one (config, arm, sample) group in one harness run, then write one `PublicGrade` per instance from its report. The design does not say when those records are written. If they are written after the run, an interruption leaves nothing recorded, and a rerun evaluates the whole group again. That contradicts line 398, "a rerun skips what is recorded". Write each instance's grade as its report is read, or run the harness once per instance.

### [CONCERN] The sweep's "lock is gone" condition is wrong, and the staging directory and sweep changes are under-specified

Line 144 and test line 460 say the sweep removes a sandbox "whose lock is gone". The sweep judges the lock's owner: it removes a sandbox when `is_orphan(read_lock(lock))` is true (replay/sandbox.py:211-212). A kill leaves the lock in place, as line 223 correctly says, so a test written from line 460 checks a state a kill never produces. Two more gaps. Line 215 names the staging directory after the sandbox id, but the tree is `root/<id>` (history_free_sandbox.py:94), so the staging directory needs its own suffix in `SIBLING_SUFFIXES` (benchmark/sandbox.py:39). And the container removal runs inside a sweep documented as never raising (replay/sandbox.py:171-181), so it must be best-effort, and fix and slice runs must not need Docker. Correct lines 144 and 460 and state these.

### [CONCERN] Every replay copies the whole image directory again

Each replay enters a new `ContainerSandbox`, which copies the image's working directory out (line 215), builds the tree from the copy, and copies the build files in again (line 218). By the design's own figure (line 489) that is about 4 GB per enter, and each tree then holds the same build files. Across 200 replays (line 520) that is roughly 800 GB of copying, and the 900-second install timeout (config/keys.py:643-646) that bounds each copy is never sized against it. Build the staged copy once per case per run, and give each replay its own `HistoryFreeSandbox` from that copy.

### [CONCERN] The branch is created twice, so every public replay fails on the second checkout

Step 6 (line 219) checks out `benchmark-replay` on enter. `FixCaseRunner.run` already calls `sandbox.checkout_branch(PRODUCER_BRANCH)` before dispatch (case_runners.py:208). `git checkout -b` on an existing branch fails, `checkout_branch` raises `SandboxError` (benchmark/sandbox.py:119-126, history_free_sandbox.py:125-133), and `replay_one` records that as `environment_failed` (replay_one.py:246-247). If `PublicCaseRunner` reuses `FixCaseRunner.run`, which D4 and the duplication finding below both point toward, every public replay fails this way. Assign the checkout to one place and say which.

### [CONCERN] `ContainerSandbox` and `PublicCaseRunner` duplicate existing classes and omit a confinement step

`PublicCaseRunner` (line 96) would repeat `FixCaseRunner`'s `run`, `resume`, `_env` and `classify` (case_runners.py:192-249). `ContainerSandbox` (line 210) would repeat `BenchmarkSandbox`'s lock, home, producer environment, confinement write and cleanup (benchmark/sandbox.py:176-219). None of D5's enter and exit steps writes the confinement. Without it, `under_confinement` finds no denied roots (replay_one.py `_leak_result`). Repeating the code breaks the project's no-duplication rule. Parameterize `FixCaseRunner` by pipeline and arms, and build `ContainerSandbox` as a `BenchmarkSandbox` with a different tree source.

### [CONCERN] The relay's failure modes are not enumerated

Lines 311-315 cover the happy path, a timeout and a disconnect. They do not say what the wrapper returns when the container has exited or `docker exec` fails, how a malformed request is answered, whether output is capped (a command that prints without limit), whether requests run concurrently, or what the producer sees when the relay thread dies. Each is a new message path, and the project rules require an explicit handling strategy for each. Add them, with the exit code each produces.

### [CONCERN] Timeouts on `docker exec` do not stop the process inside the container

Line 315 says a command past `benchmark.suite_timeout_s` is stopped. The relay can stop only the host-side `docker exec` client. As I understand Docker's exec behavior (not tested here), killing that client does not stop the process it started, so a hung test keeps running in the container and shares it with the next `testbed` call. Specify an in-container kill, such as a `timeout` wrapper inside the exec or killing the process by its pid, and add a test that the process is gone after the timeout.

### [CONCERN] `_usage` changes cost and cap for existing fix and slice replays, outside the success criteria

Line 250 changes `_usage` to read every round. Today it reads each step's `action_results` only (benchmark/replay_outcome.py:117-123). `spent_usd` drives the per-replay cap and the pause answer (replay_one.py:156), so for fix and slice replays that have prior rounds, the change alters cost, cap and pause behavior. The success criteria (line 392) protect only the plan, record ids and diffs. State the change for existing kinds and add a test that pins their cost, or confine the change to the loop-on arm.

### [CONCERN] Several mechanisms are heavier than the slice needs

Cut or defer these before building:
(a) The request-and-reply file fallback (line 495) is a second protocol that nothing designs. Decide it only if the first implementation task shows the socket is blocked.
(b) `arm` on every `CaseKindRunner.run`, and `arms` on every runner and double (lines 113-114, 127). Only the public runner has two arms. The `--arm` refusal can read the case-kind table in `bench_plan`.
(c) "Provides to Other Slices" (lines 359-361) generalizes `ReplayArm` and `ContainerSandbox` for kinds that no slice plans (line 363). Drop it.
(d) `public-cases show` (line 335) is not in the plan's success criteria. Keep it only if the walkthrough needs it.

### [CONCERN] Prose repeats the Test Cases section and narrates the superseded D11 design

D11 (lines 302-304) narrates the rejected first version and its fallback, which belongs in the PM ruling record. D3's "candidates run out" (line 184) and D5's failure list (lines 223-224) restate Test Cases lines 445 and 449-450. Lines 325-327 restate project rules. Keep the decided behavior in the decision, and the expected result in the Test Case line only.

### [NOTE] The file table omits `leak_scan.py`, where `LEAK_RULES_VERSION` is defined

Line 119 says `LEAK_RULES_VERSION` changes in `leak_rule_source.py`, `leak_rules.py` or `leak_git_package.py`. It is defined at leak_scan.py:35. Add that file to the table.

### [NOTE] 428 is a prerequisite here but not in the plan's dependency list

The frontmatter (line 11) and line 74 make 428 a dependency. The plan entry for 429 lists `[421, 423, 424, 425]` (project-documents/user/architecture/420-slices.model-benchmark.md). The plan's order puts 428 first, so this is a bookkeeping gap. Update the plan's list or note the ordering here.

### [NOTE] The verdict and seed come from `compare_pair`, not `bootstrap_mean_interval`

Line 284 cites `bootstrap_mean_interval` for the verdict. That function returns only an interval and takes a seed. The verdict (`too_few_cases`, `not_distinguishable`, sign) comes from `compare_pair` (benchmark/paired_stats.py:88-103), seeded by `pair_seed` (line 62). Name those.

### [NOTE] `live` is not a registered pytest marker

Line 391 asks for a test marked `live`. `pyproject.toml` registers `real_history`, `network` and `host_cf` (lines 100-104) and not `live`. Register it with the test.

### [NOTE] `benchmark.public_pull_timeout_s` has no stated default

The key is added to `config/keys.py`, but no default is given. Line 489 records a 25-minute pull, so a default below that would reject a real candidate with a pull timeout. Give the default and its basis.

### [NOTE] `--repo` means a path in the other benchmark commands but `OWNER/NAME` here

`sq benchmark run`, `grade`, `replay-show` and `fix-cases` take `--repo` as a repository path (cli/commands/benchmark_run.py:275 and others). Line 177 uses the same flag for `OWNER/NAME`. Use a distinct name.

### [NOTE] The export script names SWE-bench fields outside the two modules the design allows

Line 325 says every SWE-bench name lives in `public_source.py` or `public_harness.py`. `export_public_rows.py`, which runs under the harness's `uv` environment, must name the dataset and its fields, and it cannot import squadron. State that exception, or pass the names in as arguments. Also state how the script is located and invoked, which the design does not.

### [NOTE] The records of recipe reviews inside a sandboxed run have no stated destination

A recipe review needs a record sink, which the executor builds from the run's cwd and the store setting (pipeline/executor.py:666; metrology/store.py:74-83). Inside a benchmark sandbox the cwd is the tree, and the sandbox's `config.toml` is a copy of the user's (benchmark/scrubbed_env.py:18). Depending on the store setting, loop-on reviews' records either land in the sandbox home and are lost, or land in the real store and mix into real-work reports, which architecture 20261118 says read them. State which, and test it.

### [NOTE] Public cases' `project_id` is the upstream repository, and the record key is not named

`BenchmarkCase.project_id` is the upstream repository's identity (line 163). The storage table says every new payload is "keyed on ProjectId" (line 347) without saying which. `list_cases` filters on the case's project (metrology/benchmark_store.py:82-89). Nothing lists public cases by project today, but name the key used for `PublicQualification` and `PublicGrade`.

### [NOTE] `uv` needs the package index on first use

Line 77 says a run and a grade need no network once the images are local. `uv run --with` installs the pinned harness from the package index on first use, so a grade on a fresh machine needs it. Say so, or state the pre-install step.

### [PASS] Walkthrough flags and the test updates named for the `review` step match the code

`--samples`, `--sample`, `--max-cost-per-replay`, `--keep`, `replay-show --diff`, `sq run --io-dir` and `--producer-only` all exist. `FixStepType.producer_only_config` is the seam the design describes (pipeline/steps/fix.py:108-110), and `fix.yaml` has the `commit-to` and `issue-file` parameters the walkthrough uses. The tests named at lines 480-481 exist and pin the behavior the design changes (tests/pipeline/test_context_forge_need.py:74, 82-90; tests/pipeline/steps/test_fix_step.py:33).

### [PASS] The replay-side claims about existing code hold

`replay_one` diffs from `case.start_sha` (replay_one.py:98), as D6 says. `_usage` reads only `action_results` (replay_outcome.py:117-123), as D7 says. `_ABSENCE` and the `classify_producer_run` order match D7 (replay_outcome.py:44-53, 165-184). The test doubles that line 127 names exist: `FakeSandbox` in tests/benchmark/test_replay_one.py:73 and tests/benchmark/test_fix_case_runner.py:80, and `SandboxDouble` in tests/benchmark/slice_runner_support.py:154-165. The two runner doubles that define `requalify` are in test_bench_refusals.py:55 and test_replay_one.py:125.

### Run Digest

- Response length: 34639 chars
- Response is newline-free: no
- Tool calls made: 64
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 65
- Tokens — prompt / cached / cache write / completion / reasoning: 5350724 / 5050983 / 299689 / 191130 / not computed
- Duration: 929.9 s
- Cost: $0.87 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 33
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 33
- Finding-shaped matches — surviving validation: 33
