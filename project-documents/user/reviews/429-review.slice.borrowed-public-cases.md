---
docType: review
layer: project
reviewType: slice
slice: borrowed-public-cases
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/429-slice.borrowed-public-cases.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261202
dateUpdated: 20261202
reviewedSha: 07321da2be60f55438dcf02552e17fa6694d164b
reviewedBlob: 93f42a3a714f10615fadc2e4ceec1db28ae0dad8
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 93
injected:
  - key: input
    path: "project-documents/user/slices/429-slice.borrowed-public-cases.md"
    chars: 43772
    sha256: fad9ea7f7b1e461086635570422f6c0e52883997bbf11d16fcafb573f6645a41
    whole: true
  - key: against
    path: "project-documents/user/architecture/420-arch.model-benchmark.md"
    chars: 35942
    sha256: 05ab78ac9a6210fe0b237051eb22ad759365c1ec7dc0937e17518dec44b6bc16
    whole: true
filesRead:
  - "src/squadron/benchmark/case_runners.py"
  - "src/squadron/benchmark/sandbox.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/replay/history_free_sandbox.py"
  - "src/squadron/replay/sandbox.py"
  - "src/squadron/metrology/benchmark_environment.py"
  - "src/squadron/pipeline/steps/fix.py"
  - "src/squadron/data/pipelines/fix.yaml"
  - "src/squadron/data/pipelines/implement.yaml"
  - "src/squadron/pipeline/steps/review.py"
  - "src/squadron/pipeline/commit_plan.py"
  - "src/squadron/pipeline/actions/commit.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/benchmark/replay_one.py"
  - "src/squadron/benchmark/replay_records.py"
  - "src/squadron/metrology/benchmark_replay_models.py"
  - "src/squadron/benchmark/bench_refusals.py"
  - "src/squadron/benchmark/leak_rule_source.py"
  - "src/squadron/benchmark/bench_runner.py"
  - "src/squadron/benchmark/bench_report.py"
  - "src/squadron/data/pipelines/review.yaml"
  - "project-documents/user/architecture/420-slices.model-benchmark.md"
  - "src/squadron/metrology/benchmark_models.py"
  - "src/squadron/pipeline/producer_only.py"
  - "src/squadron/cli/commands/benchmark_grade.py"
  - "src/squadron/cli/commands/benchmark_run.py"
  - "src/squadron/benchmark/leak_git_package.py"
  - "src/squadron/benchmark/scrubbed_env.py"
searches:
  - "list_files project-documents/user/**/*420-slices* in ."
  - "list_files squadron/benchmark/*.py in ."
  - "list_files squadron/pipeline/**/*.py in ."
  - "list_files project-documents/user/slices/42*.md in ."
  - "list_files squadron/metrology/*.py in ."
  - "list_files **/benchmark/case_runners.py in ."
  - "list_files **/steps/fix.py in ."
  - "list_files **/fix.yaml in ."
  - "list_files src/squadron/benchmark/*.py in ."
  - "list_files src/squadron/pipeline/**/*.py in ."
  - "list_files src/squadron/metrology/*.py in ."
  - "list_files src/squadron/cli/commands/benchmark*.py in ."
  - "list_files src/squadron/data/pipelines/*.yaml in ."
  - "list_files src/squadron/replay/*.py in ."
  - "grep def checked|def keep|def cleanup|start_sha|class HistoryFreeSandbox|def __enter__|class SandboxError in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def is_orphan|def read_lock|def current_process_lock|class ProcessLock|def to_json in /Users/manta/source/repos/manta/squadron/src/squadron/core"
  - "grep sweep_benchmark_orphans|RECALL_DIRS|guarded_elsewhere in /Users/manta/source/repos/manta/squadron/src"
  - "grep class CaseKind|class ProducerOutcome|class ReplayArm|class AbsenceClass|PUBLIC|class ImplementationReplay|review_loop|arm: in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep RUN_START_HEAD|REVIEWS_DIR\\b|class CommitSubject|FIX_REVISION|def needs_context_forge|producer_only in /Users/manta/source/repos/manta/squadron/src"
  - "grep diff_base|missing|def _diff|needs_context_forge|context.forge|cf_project|no diff|\"diff\"|DIFF|merge.base|start_head in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep CommitSubject\\.FIX|FIX\\b|stage_all|def plan_commit|def _paths_for|slice_index is None|CommitTargetError\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def fix_plan_from_context|def fix_commit_plan|def commit_target_from_params|def _check_placement|commit_each_iteration|def _planning_message|_PLANNING_SUBJECTS = in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def fix_plan_from_context|def fix_commit_plan|commit_each_iteration in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep pip|OWN_PACKAGE|GIT_OR_HOST|LEAK_RULES_VERSION|download|wheel|uv in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/leak_rules.py"
  - "grep download|\"wheel\"|\"install\"|pip|uv\\b|OWN_PACKAGE|GIT_OR_HOST|LEAK_RULES_VERSION|def _package|verb in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep mix|kind|def build_replay_plan|def plan_|CaseKind|case_runner_for|REPLAY_ID|def replay_id|sample in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/bench_plan.py"
  - "grep \"--samples?\"|\"--max-cost-per-replay\"|\"--keep\"|\"--max-cost\"|\"--review-model\"|\"--review-cost\"|\"--case\"|\"--arm\"|\"--sample\"|\"--diff\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep public_|suite_timeout_s|install_timeout_s|pull_timeout in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep def bootstrap_mean_interval|MIN_|minimum|too few|_MIN\\b|def _min in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def issue_number|def parse_issue_ref|source_ref in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep sandbox_factory|BenchmarkSandbox\\(|leak_rules_for|LeakRuleSource|register_case_runner|def _sandbox|requalify_cache|CaseKind\\. in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files tests/**/{test_replay_one,test_fix_case_runner,slice_runner_support,test_mixed_kinds,test_bench_refusals,test_context_forge_need,test_fix_step,test_producer_only,test_review_step,test_sandbox}*.py in ."
  - "grep class FakeSandbox|class SandboxDouble|def start_sha|start_sha=|class .*Runner.*:|arms|def run\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep LEAK_RULES_VERSION|list\\(CaseKind\\)|list\\(ProducerOutcome\\)|list\\(CommitSubject\\)|CommitSubject\\)|ReplayFields\\(|_ABSENCE|needs_context_forge|known_keys|guarded_elsewhere|_SIBLING_SUFFIXES|RECALL_DIRS in /Users/manta/source/repos/manta/squadron/tests"
  - "grep review|REVIEW|loop in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_context_forge_need.py"
  - "grep review:\\s*\\{|^\\s*- review:|review: *$ in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep def _review_slice|slice.*resolve|resolve.*slice|cf_client.*slice|current_branch.*slice|slice_index_from_branch|parse_slice_branch in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep required_inputs|name: code|BuiltinReviewTemplate.CODE|\"code\" in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep exclude|REVIEWS|project-documents|status|ls-files|untracked|def _changed|def changed_paths|porcelain in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/fix_commit.py"
  - "grep porcelain|ls-files|exclude|def changed|def dirty|status in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/fix_git.py"
  - "grep 429|borrowed|sympy__sympy-20590|SWE-bench|public in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep 5\\.0\\.2|harness 5|swebench in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "list_files project-documents/**/*428* in ."
  - "grep def normalize_remote_url|class ProjectId|def derive_project_id in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep reference_sha in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep kill|killpg|timeout|start_new_session|class ProcessRunner|def run in /Users/manta/source/repos/manta/squadron/src/squadron/core/process_runner.py"
  - "grep def read_request|def run_command|class .*Relay|socket|AF_UNIX|docker exec|\"exec\" in /Users/manta/source/repos/manta/squadron/src"
  - "grep def report|def grade|def run_cmd|@benchmark_app\\.command|add_typer|register|app\\.command\\(\"(report|grade|run)\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep auth_state|auth-check|AuthAnswer|check_plan\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_run.py"
  - "grep def parse_issue_ref|_ISSUE|re\\.compile in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/fix_issue.py"
  - "grep class FixQualification|class SliceQualification|outcome:|rejection:|detail:|def qualification_for in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep in CaseKind|len\\(CaseKind|CaseKind\\)\\)|UnregisteredCaseKind|_TABLES|TABLE_FOR|register_table|kind_tables in /Users/manta/source/repos/manta/squadron"
  - "grep UV_RUN|\"run\"|--with|UV_TOOL|UV_PIP|UV_ADD|def own_package_hits|_OWN_VERBS|def _uv in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/leak_git_package.py"
  - "grep \\*\\*\\((42[0-9])\\)\\*\\* in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep \\((42[1-8])\\) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep 42[78] in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep BENCHMARK_INSTALL_TIMEOUT_KEY|benchmark.install_timeout_s|install_timeout_s\"\\s*:|\"benchmark\\.install_timeout_s\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ProducerOutcome\\.|in ProducerOutcome|ProducerOutcome\\) in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep PATH|SYSTEM|/usr/local|/usr/bin|/opt/homebrew|system_dirs|SYSTEM_PATH in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/scrubbed_env.py"
  - "grep merged_params|ActionContext\\(|params= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def any_step_needs_context_forge|needs_context_forge\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ActionContext\\(|params=\\{\\*\\*|\\*\\*merged_params|\\*\\*run_params|merged_params\\) in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
sectionsInDocument: 42
sectionsCovered: 42
effort: xhigh
turns: 94
promptTokens: 11963437
cachedTokens: 11591857
cacheWriteTokens: 371470
completionTokens: 200874
durationSeconds: 908.8
costUsd: 1.291918
costBasis: provider
runId: run-20261202-p4-b65b6bfe
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: concern
    category: regression
    summary: "The cf rule would drop the precheck for `sq run review`, which still needs cf"
    location: "src/squadron/data/pipelines/review.yaml:10-13"
    conflictsWith: "project-documents/user/slices/429-slice.borrowed-public-cases.md"
  - id: F002
    severity: concern
    category: state-management
    summary: "Harness logs under `public-grade/` are deleted by the next sweep"
    location: "src/squadron/replay/sandbox.py:201-215"
  - id: F003
    severity: concern
    category: state-management
    summary: "The staging directory's name collides with the tree and is invisible to the sweep"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:215"
  - id: F004
    severity: concern
    category: state-management
    summary: "A container with no directory is never swept, so a failed removal is permanent"
    location: "src/squadron/replay/sandbox.py:188-219"
  - id: F005
    severity: concern
    category: error-handling
    summary: "Killing the `docker exec` client does not stop the command inside the container"
    location: "src/squadron/core/process_runner.py:156-160"
  - id: F006
    severity: concern
    category: error-handling
    summary: "An `OSError` during container enter escapes `replay_one` and stops the run"
    location: "src/squadron/benchmark/replay_one.py:246-247"
  - id: F007
    severity: concern
    category: integration
    summary: "`FIX_REVISION` has no path through the commit action as written"
    location: "src/squadron/pipeline/commit_plan.py:319-333"
  - id: F008
    severity: concern
    category: data-integrity
    summary: "Requalification can leave a stored qualification that every grade rejects"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:231"
  - id: F009
    severity: concern
    category: architecture-alignment
    summary: "Requalification triggers only on image id and harness version, narrower than the architecture"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:231"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F010
    severity: concern
    category: architecture-alignment
    summary: "The grader identity drops the environment identity the architecture requires, without saying so"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:272"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F011
    severity: concern
    category: data-integrity
    summary: "A changed row for a recorded instance can enter the set without its gold evaluation"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:183"
  - id: F012
    severity: concern
    category: integration
    summary: "Production revision commits will stage the review files the loop writes"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:229"
  - id: F013
    severity: concern
    category: leak-rules
    summary: "`uv run --with` fetches the package from the index, and no leak rule catches it"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:296"
  - id: F014
    severity: concern
    category: error-handling
    summary: "Three I/O paths have no stated failure outcome"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:105"
  - id: F015
    severity: concern
    category: integration
    summary: "The 428 dependency has no specification anywhere"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:74"
  - id: F016
    severity: concern
    category: configuration
    summary: "The pull timeout has no default, and the trial's pull would exceed the sibling default"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:180"
  - id: F017
    severity: concern
    category: proportionality
    summary: "The design carries more mechanism than the slice's three success criteria need"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md"
  - id: F018
    severity: note
    category: documentation
    summary: "The change table omits three files that the design changes"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:107-127"
  - id: F019
    severity: note
    category: documentation
    summary: "The frontmatter dependencies disagree with the plan"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:6-12"
    conflictsWith: "project-documents/user/architecture/420-slices.model-benchmark.md"
  - id: F020
    severity: note
    category: documentation
    summary: "D1 attributes harness 5.0.2 to the plan entry, which does not say it"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:154"
  - id: F021
    severity: note
    category: verification
    summary: "`bootstrap_mean_interval` is not the verdict function"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:284"
  - id: F022
    severity: note
    category: data-integrity
    summary: "The `EnvironmentIdentity` field list is incomplete"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:230"
  - id: F023
    severity: note
    category: data-integrity
    summary: "`reference_sha` holds a non-commit, and other paths treat it as a commit"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:166"
  - id: F024
    severity: note
    category: verification
    summary: "Kept sandboxes lose their lock, and the container's fate under `--keep` is unspecified"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:420"
  - id: F025
    severity: note
    category: architecture-alignment
    summary: "A non-applying patch is counted as a harness absence without justification"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:268"
  - id: F026
    severity: note
    category: error-handling
    summary: "The relay socket's path length is unchecked"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:312"
  - id: F027
    severity: pass
    category: verification
    summary: "The producer-only narrowing and the `fix.yaml` claims hold"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:194-202"
  - id: F028
    severity: pass
    category: verification
    summary: "The producer's PATH holds no Docker command or variable"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:226"
  - id: F029
    severity: pass
    category: verification
    summary: "The existing names and test doubles the design relies on exist"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:113-127"
---

# Review: slice — slice 429

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The cf rule would drop the precheck for `sq run review`, which still needs cf

`review.yaml` declares `slice: required` as a pipeline param. Its review step names no `slice` key (lines 10-13). The design's rule (line 203, test line 479) keys on the step's own `slice` key. After the change, `ReviewStepType.needs_context_forge` returns False for this step, so neither `run.py:396-397` nor the executor's `_project` gather runs. The review action still gets `slice` because the executor passes pipeline params into every action (`executor.py:1180`), and it resolves the slice through cf (`actions/review.py:291-301`). A run without cf then fails mid-run with a missing-input error instead of the up-front "needs Context Forge" refusal. The rule should check the slice the action will receive (the step key or the pipeline param). Changing `review.yaml` to pass `slice: "{slice}"` would also fix it, as the other pipelines do. Either way the test at line 479 needs a case for a pipeline-level slice.

### [CONCERN] Harness logs under `public-grade/` are deleted by the next sweep

Line 146 says the orphan sweep leaves `benchmark_root()/public-grade/<id>/` alone. The sweep skips only directories named in `guarded_elsewhere`, and for benchmark that is `RECALL_DIRS` (`src/squadron/benchmark/sandbox.py:45, 53-61`). A directory with no lock is treated as an orphan: `read_lock` returns None and `is_orphan(None)` returns True (`src/squadron/core/process_lock.py:124-127`). `grade` sweeps at its start (`src/squadron/cli/commands/benchmark_grade.py:173`), and `run` sweeps through `bench_runner`. So the next grade or run deletes the previous grade's logs. `bench_runner._sandbox_directories` (`bench_runner.py:46-52`) also counts the directory as a sandbox. Add it to the guard the way `RECALL_DIRS` is guarded, with a test like `test_benchmark_sandbox.py:194-197`. Keeping logs only on a harness failure (see the proportionality finding) avoids the guard entirely.

### [CONCERN] The staging directory's name collides with the tree and is invisible to the sweep

Step 2 names the staging directory "after the sandbox id". The tree is already `<root>/<id>` (`history_free_sandbox.py:93-94`), so that name collides. A suffix is needed. The sweep pairs siblings only by the suffixes in `SIBLING_SUFFIXES` (`.home`, `.out`; `benchmark/sandbox.py:37-39`). `bench_runner.py:29` keeps its own copy of that tuple and counts with it (lines 46-52). Neither copy is in the change table (lines 107-127), which lists only the sweep in `sandbox.py`. With no suffix, the lock lookup for the staging path finds nothing, so `is_orphan(None)` is True. A concurrent `sq benchmark` process's sweep can then delete a live staging copy during steps 2–5. Add the suffix to both copies and name it in the design.

### [CONCERN] A container with no directory is never swept, so a failed removal is permanent

The sweep is directory-driven. It iterates directory entries and asks each entry's lock whether its owner is gone; it never lists containers. Line 144 and test line 460 ("a container whose lock is gone → the sweep removes it") need label-based discovery (`docker ps --filter label=…`), which the design does not specify. The cleanup order also makes this worse: line 223 removes the tree before the container, and `_cleanup` "never raises" (`benchmark/sandbox.py:219-223`). A failed `docker rm`, or a kill between the two steps, leaves a running container with no directory and no lock. Remove the container first, abort the tree removal if that fails, and state the label-based listing in the sweep.

### [CONCERN] Killing the `docker exec` client does not stop the command inside the container

Line 315 says a command past `suite_timeout_s` "is stopped" and that "the relay stops the command" when the wrapper disconnects. `ProcessRunner` kills the timed-out client's process group (`process_runner.py:156-160, 169-176`). The process started inside the container is not signalled when its exec client dies, and no TTY is attached, so the command keeps running. A hung test then keeps using the emulated container's CPU. Test line 457 checks only the exit code and a WARNING, so it would pass. Wrap the command inside the container with a kill timeout, or record its pid and kill it with a second `docker exec`, and have the test assert that no process survives. Line 220 also does not say that `docker run` is detached (`-d`). A non-detached run is bounded by `checked`'s timeout (line 224), which would kill a client that is waiting for the sandbox's whole life.

### [CONCERN] An `OSError` during container enter escapes `replay_one` and stops the run

`replay_one` catches only `EnvironmentResolutionError` and `SandboxError` around the sandbox (`replay_one.py:246-247`). Line 224 maps the `docker` calls to `SandboxError`, but step 5 (copying staged files and removing the staging directory) and step 8 (writing the instruction file and binding the relay socket) raise `OSError` on a full disk, a permission error, or a bind failure. Those escape the replay and abort the benchmark, where a per-replay `environment_failed` record was intended. A full disk is a normal case at this scale (line 489). On macOS a Unix socket path is limited to 104 bytes; the socket's path is not named and its length is not checked. State that every enter failure is a `SandboxError`, name the socket file, and add test cases beside lines 449–451.

### [CONCERN] `FIX_REVISION` has no path through the commit action as written

Line 199 says the revision commit "needs no slice, stages every changed path as the fix commit does". In the code, `FIX` is routed to `_fix_commit`, which needs a fix report from prior outputs (`actions/commit.py:100-101`; `fix_commit.py:152-158`). Any other subject goes to `_planned` and then `build_commit_plan`, whose `match` on the subject has no case for `FIX_REVISION` (`commit_plan.py:319-332`). The function then returns `paths`, which is never assigned, so the step crashes. `compose_message` also has no case for it and falls through to the planning message (`commit_message.py:43-50`). Name a new plan function that stages changed paths without a report, and say the message comes from the explicit `message` parameter. The no-change path (`actions/commit.py:126-130`) already makes no commit and does not fail, which is what line 199 needs.

### [CONCERN] Requalification can leave a stored qualification that every grade rejects

Line 231 reruns the gold evaluation when the image id differs, but does not say the result is stored. The qualification id on line 183 excludes the image id, so a new record would collide with the old one. Line 272 grades a replay whose image id differs from its case's qualification as `grader_infra_failure`. So a case that re-qualifies in a new image is rejected at grade time for every replay, after its spend. The field names also disagree with the existing contract: `_requalified` reads `outcome`, `rejection` and `detail` (`replay_one.py:132-135`; `FixQualification` uses those names, `benchmark_models.py:319-322`), while line 187 names `outcome` and `reason`. Put the image id in the qualification id, store the new record, and name the fields to match.

### [CONCERN] Requalification triggers only on image id and harness version, narrower than the architecture

Architecture line 90 says a run "re-qualifies a case whose environment identity differs". The design re-qualifies only on image id and harness version. The requalify cache in `replay_one` is keyed on `identity_digest` (`replay_one.py:125-127`), which covers the interpreter version, the installer version (the Docker server version), the platform and the scrub spec (`metrology/benchmark_environment.py:24-44`). A Docker upgrade or a change of host architecture changes the digest but not the design's trigger. Trigger on the digest (plus harness version), or amend the architecture for public cases.

### [CONCERN] The grader identity drops the environment identity the architecture requires, without saying so

Architecture line 151 says "Environment identity (lockfile hash, tool versions) is part of the grader identity", and line 80 says a report "compares only results that match, and flags the rest". D8 makes the grader identity the harness version and dataset revision, so every image falls under one identity (test line 474). The reason is sound: an image differs per case, so a per-case identity would split every comparison. But the design does not mark this as an exception to the architecture. Amend the architecture for public cases, or write the exception explicitly, including what the report still flags.

### [CONCERN] A changed row for a recorded instance can enter the set without its gold evaluation

The qualification id excludes the dataset revision (line 183), and the revision is read at each export and not pinned (line 188). A rerun skips recorded candidates without pulling their images, so the gold evaluation does not run again. The design does not say whether a skipped candidate's case comes from the recorded qualification (the old row) or from the new export row (a new `reference_sha` and case id, line 169). In the second reading, the new row enters the set without its gold patch ever having resolved on it. Requalification at run time (line 231) checks only image id and harness version, so it does not catch this either. Architecture line 90 says a case "enters the set only if the original work passes its own grade". Pin the dataset revision as a constant beside `PUBLIC_HARNESS_VERSION`, or put the row digest in the qualification id.

### [CONCERN] Production revision commits will stage the review files the loop writes

Line 229 excludes the reviews directory with `.git/info/exclude`, but only in benchmark sandboxes. In `sq run fix-reviewed`, the review action writes its file under `REVIEWS_DIR` (`review/persistence.py:40`) after each commit. The next `FIX_REVISION` commit stages every changed path, and `changed_paths` covers untracked files (`pipeline/fix_git.py:26-28`). The next review's diff, read from `RUN_START_HEAD`, then contains the earlier review. Walkthrough step 8 (line 437) expects a review file but does not say whether it is committed. Exclude `REVIEWS_DIR` from the revision commit, or state that production fix history includes review files.

### [CONCERN] `uv run --with` fetches the package from the index, and no leak rule catches it

Line 226 puts `uv` on the producer's PATH. OWN_PACKAGE matches `pip install`, `uv pip install`, `uv add`, `uv tool`, `uvx` and `pipx` (`benchmark/leak_git_package.py:16-18, 189-200`). `uv run --with <dist>` installs the package from the index into a temporary environment, and it matches nothing: `_installs_or_runs` returns None for `uv run`. Line 296 adds only `pip download` and `pip wheel`. A later release that carries the fix would then be reachable with no leak recorded, against "the answer stays out of reach" (architecture line 86). Add `uv run` with `--with`, and `python -m pip download`, to the verbs, with a test beside line 470.

### [CONCERN] Three I/O paths have no stated failure outcome

The design requires an explicit outcome for each new I/O path. Three are missing. (a) `export_public_rows.py` downloads from Hugging Face (lines 105, 133) with no timeout and no outcome for an unreachable or stalled download. (b) The harness run has a per-instance timeout (line 261) but no bound on the whole subprocess, so a stalled Docker daemon can hang a grade. (c) The relay's request read has no timeout, so a wrapper that connects and sends nothing holds a relay thread. Name a timeout and an outcome for each, and add a test row to each.

### [CONCERN] The 428 dependency has no specification anywhere

D2 (lines 170–172) and line 74 build public cases "with the constructor 428 leaves", with the hidden-test fields removed. No design file for 428 exists in `project-documents`; the only match is an archived review for slice 948. The plan has no 428 entry at all. So the fields that remain after 428 are defined nowhere: is `excluded_tests` kept, and is `grader_commands`? This slice cannot be built against a spec that does not exist. Write the constructor signature into 428's design, or state here the exact `BenchmarkCase.build` call this slice requires.

### [CONCERN] The pull timeout has no default, and the trial's pull would exceed the sibling default

`benchmark.public_pull_timeout_s` (lines 180, 224) is a new key with no default. Config keys carry defaults in a `ConfigKey` table (`config/keys.py:643-646`; the install timeout defaults to 900 s). The trial's 4 GB image took 25 minutes to pull (line 489; plan line 269). A default taken from the 900 s sibling would reject every large image as a pull timeout, and import would then write no set (line 184). State the default with a margin above the trial's 1500 s, and add its `ConfigKey` entry.

### [CONCERN] The design carries more mechanism than the slice's three success criteria need

The plan's success criteria are three: load cases, replay both arms, and report pass rate and cost with paired differences (plan lines 265–268). The design is 520 lines with eleven decisions, eight new modules, a CLI group, a pipeline and about 25 changed files. Cuts that keep the plan's criteria:
1. D11's first paragraph (lines 302–307) narrates the superseded design. Keep the ruling and the mechanism.
2. The `--arm` filter on `sq benchmark run` (lines 245, 336, 343, 462). The plan runs both arms; cut the filter.
3. `public_source.py` (line 91). Fold its constants into `public_harness.py` (line 92), the other module that knows SWE-bench.
4. Harness logs kept under `public-grade/` (line 146). Keep them only when a harness run fails, or drop them. This also removes the guard the first finding needs.
5. Cost-difference intervals per pair (line 284). Report cost as means and totals, and keep intervals on the resolved fraction.
6. "Technology Choices" (317–321) and "Patterns and Conventions" (323–327) restate the plan and the general rules. Delete both.
7. Lines 312–313 and 495 describe two transports (a socket, and request and reply files). Pick one. The socket is the unknown (line 488), so state which one the first task proves.

### [NOTE] The change table omits three files that the design changes

`LEAK_RULES_VERSION` is defined in `benchmark/leak_scan.py:35`, not in the three files D10 lists (lines 119, 297). Its bump marks every existing fix and slice replay stale in reports (`bench_report.py:240-244`), which the design should say. Group registration for `public-cases` belongs in `cli/commands/benchmark.py:46-52`. `bench_runner.py` is missing (see the sweep finding).

### [NOTE] The frontmatter dependencies disagree with the plan

The frontmatter lists 421, 423, 424, 425 and 428. The plan's entry for 429 lists [421, 423, 424, 425] (plan line 273). Architecture amendment 20261129 orders 428 before 429, so 428 probably belongs in the plan entry too. Until the two agree, the design and the plan disagree.

### [NOTE] D1 attributes harness 5.0.2 to the plan entry, which does not say it

The plan entry records the trial's date, case, timings and result (plan line 269), but not a harness version. Move the version into the design's own record, or cite the trial where it is written.

### [NOTE] `bootstrap_mean_interval` is not the verdict function

The design cites `bootstrap_mean_interval` for each pair's verdict. That function returns only the interval (`benchmark/paired_stats.py:72-85`). The five-case minimum that the walkthrough's "too few cases (2)" depends on is in `compare_pair` (`paired_stats.py:88-97`). Name `compare_pair`.

### [NOTE] The `EnvironmentIdentity` field list is incomplete

Line 230 lists five fields. The model also requires `language` and `scrub_spec_version` (`metrology/benchmark_environment.py:24-30`), and its digest covers them. Name the values for the container.

### [NOTE] `reference_sha` holds a non-commit, and other paths treat it as a commit

`candidate_from_case` runs `git show -s … reference_sha` (`benchmark/fix_case_candidate.py:43-46`). `LeakRuleSource` reaches it for every non-slice kind (`leak_rule_source.py:96-102`). The design's invariant ("no code runs git on this field for a public case") holds only while every such path branches on kind. Make a missed branch fail loudly, for example with a shape assertion on the sha.

### [NOTE] Kept sandboxes lose their lock, and the container's fate under `--keep` is unspecified

Walkthrough step 4 inspects a kept sandbox and expects no container. `keep()` leaves the lock, and only `cleanup()` removes it (`replay/history_free_sandbox.py:100-102, 135-138`). Once the process exits, the lock is orphaned, so the next benchmark command's sweep removes the kept tree. Step 4 works only if no other benchmark command runs first. Line 225 ties container removal to the tree, so what happens to the container under `--keep` is not stated.

### [NOTE] A non-applying patch is counted as a harness absence without justification

"Patch did not apply" is classed as a harness absence, which drops the case for every config. A committed diff can fail to apply because of what the producer wrote (a binary edit, or a mode change). The architecture counts a config-caused failure as a fail (architecture line 107). Say which cause the design assumes, and why.

### [NOTE] The relay socket's path length is unchecked

The socket lives under the sandbox home, `~/.config/squadron/benchmark/<id>.home/`. For a short user name that is about 83 bytes, and the macOS limit is 104. Longer home paths will fail at bind (see the `OSError` finding). Name the file and assert the length in a test.

### [PASS] The producer-only narrowing and the `fix.yaml` claims hold

`FixStepType.producer_only_config` is the seam the design names (`pipeline/steps/fix.py:108-110`). In `fix-reviewed`, `select_producer_step` finds exactly one producer step, `fix`, so `--producer-only` keeps only `fix` and records `loop` as skipped (`pipeline/producer_only.py:62-105`). `fix.yaml` is one step, as stated. The loop controls match `implement.yaml` lines 26–33. `RUN_START_HEAD` is merged into params (`executor.py:612`).

### [PASS] The producer's PATH holds no Docker command or variable

`SYSTEM_PATH_DIRS` is `/usr/bin`, `/bin`, `/usr/sbin` and `/sbin` (`benchmark/scrubbed_env.py:22`), and `HARNESS_TOOL_ALLOWLIST` is `git` and `uv` (line 19). `PASS_THROUGH_VARIABLES` contains no Docker variable (lines 23–32). Line 226's claim holds.

### [PASS] The existing names and test doubles the design relies on exist

`CaseKindRunner`, `ReplaySandbox`, `Requalification`, `HistoryFreeSandbox.checked` and `start_sha`, `RUN_START_HEAD`, `REVIEWS_DIR`, `ProducerOutcome`, `_ABSENCE`, `_usage` (which reads only the last round, as line 250 says), `normalize_remote_url` and the `--keep`, `--samples`, `--max-cost-per-replay`, `--producer-only`, `--io-dir` and `replay-show --diff` flags all exist. So do `FakeSandbox`, `SandboxDouble`, the runner doubles and the test files named on line 127.

### Run Digest

- Response length: 40144 chars
- Response is newline-free: no
- Tool calls made: 93
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 94
- Tokens — prompt / cached / cache write / completion / reasoning: 11963437 / 11591857 / 371470 / 200874 / not computed
- Duration: 908.8 s
- Cost: $1.29 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 29
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 29
- Finding-shaped matches — surviving validation: 29

## Resolution

- [concern] The cf rule would drop the precheck for `sq run review` — changed: `review.yaml`'s step passes `slice: "{slice}"` (D4, change table), with a test line for `sq run review` without cf.
- [concern] Harness logs under `public-grade/` are deleted by the next sweep — changed: logs are no longer kept there; the harness writes to a temporary directory outside `benchmark_root()`, and a failed run logs the end of its output at WARNING.
- [concern] The staging directory's name collides with the tree and is invisible to the sweep — changed: the staging directory is the sandbox path with a `.stage` suffix in `SIBLING_SUFFIXES`, and `bench_runner.py` uses that tuple in place of its own copy; test line added.
- [concern] A container with no directory is never swept — changed: the sweep lists containers by label, exit and failed enter remove the container before the tree, and a failed `docker rm` leaves the tree and lock for the sweep; test lines added.
- [concern] Killing the `docker exec` client does not stop the command inside the container — changed: the command runs as a process-group leader and is stopped by a second `docker exec` that kills the group (D11); `docker run` is detached (D5); the test line asserts no process survives.
- [concern] An `OSError` during container enter escapes `replay_one` — changed: every enter failure leaves as `SandboxError` (D5), the socket file is named `testbed.sock` with a length check before the bind (D11); test line added.
- [concern] `FIX_REVISION` has no path through the commit action — changed: D4 names `fix_revision_commit_plan` in `pipeline/fix_commit.py`, routed from the commit action, with the message from the step's `message` parameter.
- [concern] Requalification can leave a stored qualification that every grade rejects — changed: a requalification stores a new record (the id now carries the environment identity digest), the grade compares the local image with the replay's recorded image id and not with the qualification, and the fields are `outcome`, `rejection`, `detail`.
- [concern] Requalification triggers only on image id and harness version — changed: it triggers on the environment identity digest and the harness version (D5).
- [concern] The grader identity drops the environment identity without saying so — changed: D8 states the exception to the architecture, its reason, and what stays checked per replay. The architecture file was not edited.
- [concern] A changed row for a recorded instance can enter the set without its gold evaluation — changed: the row digest is in the qualification id and in the skip match, so a changed row is qualified again (D3); test line added.
- [concern] Production revision commits will stage the review files the loop writes — changed: the revision commit leaves out paths under `REVIEWS_DIR` everywhere, which replaces the sandbox-only exclude entry (D4, D5); walkthrough step 8 says the review file is uncommitted.
- [concern] `uv run --with` fetches the package from the index — changed: `uv run --with` and `python -m pip` downloads are added to `OWN_PACKAGE` (D10), with a test line.
- [concern] Three I/O paths have no stated failure outcome — changed: the export runs under the pull timeout and fails import with an error (D3); the harness subprocess has an overall bound that grades `grader_timeout` (D8); the relay closes a connection with no request after `RELAY_REQUEST_TIMEOUT_S` (D11). One test line each.
- [concern] The 428 dependency has no specification anywhere — changed: D2 states the `BenchmarkCase.build` call (every test-set, fixture and grader-command field empty), so the slice does not depend on which fields 428 removes. The finding's claim that the plan has no 428 entry is wrong: it is entry 21 of `420-slices.model-benchmark.md`. 428 still has no design file.
- [concern] The pull timeout has no default — changed: default 3600 s, stated in D3 and the change table.
- [concern] The design carries more mechanism than the success criteria need — changed, all seven items: D11's narration cut; `--arm` cut; `public_source.py` folded into `public_harness.py`; kept harness logs dropped; the cost-difference interval dropped (the mean paired cost difference stays, since the plan asks for paired differences); "Technology Choices" and "Patterns and Conventions" deleted; one transport (the Unix socket), and the slice stops for a design change if the first task shows it blocked.
- [note] The change table omits three files — changed in part: `leak_scan.py` added where the table placed `LEAK_RULES_VERSION` wrongly, and `bench_runner.py` added by the staging finding. `cli/commands/benchmark.py` and the stale-scan remark not added (a note adds no material).
- [note] The frontmatter dependencies disagree with the plan — no change: the first review required 428 as a dependency here; the plan's 429 entry is the side to update, and it is not the reviewed file.
- [note] D1 attributes harness 5.0.2 to the plan entry — changed: the version is now stated as the design's own fact.
- [note] `bootstrap_mean_interval` is not the verdict function — changed: D9 names `compare_pair`.
- [note] The `EnvironmentIdentity` field list is incomplete — no change: an omission, not a wrong fact.
- [note] `reference_sha` holds a non-commit — no change: asks for new material.
- [note] Kept sandboxes lose their lock, and the container's fate under `--keep` — changed in part: D5 now says the container is removed in a kept sandbox too. The sweep of kept trees is existing behaviour and is left.
- [note] A non-applying patch is counted as a harness absence — no change: asks for new material.
- [note] The relay socket's path length is unchecked — covered by the `OSError` finding's change.
- [pass] The producer-only narrowing and the `fix.yaml` claims hold — no change.
- [pass] The producer's PATH holds no Docker command or variable — no change.
- [pass] The existing names and test doubles the design relies on exist — no change.
