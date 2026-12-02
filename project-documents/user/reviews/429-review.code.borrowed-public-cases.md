---
docType: review
layer: project
reviewType: code
slice: borrowed-public-cases
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/429-slice.borrowed-public-cases.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261202
dateUpdated: 20261202
reviewedSha: 328353b14bcfeca3a86233b41ab3a6f91d879877
reviewedBlob: 0f046cc42055045b44160e93417d7c4d325fa009
reviewedBlobCurrent: true
revision_number: 2
injected: []
filesRead:
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/commit.py"
  - "src/squadron/metrology/grade_models.py"
  - "src/squadron/benchmark/replay_review_loop.py"
  - "src/squadron/benchmark/report_public.py"
  - "src/squadron/benchmark/public_grade_plan.py"
  - "src/squadron/benchmark/container_sandbox.py"
  - "src/squadron/data/pipelines/fix-reviewed.yaml"
  - "pyproject.toml"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/benchmark/replay_outcome.py"
searches:
  - "list_files **/fix-reviewed* in /Users/manta/source/repos/manta/squadron"
  - "grep \"slice\"|_INPUT_PASSTHROUGH_KEYS in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep \"docker\"|DOCKER_PROGRAM\\s*=|DOCKER\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep live_docker in /Users/manta/source/repos/manta/squadron"
  - "grep def prepare\\(|def none\\(|def cleanup\\(|def with_tools|def grant_carryover_into_home|def link_extra_tools_into_home in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/scrubbed_env.py"
  - "grep ^URL_FIELD|^URL_FETCHERS|^COMMAND_FIELD|URL_FETCHERS\\s*=|URL_FIELD\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep def report_rows|def usage_totals|def action_usage_row in /Users/manta/source/repos/manta/squadron/src/squadron/stats"
  - "grep def _stage_and_commit|def writer_models in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/commit.py"
  - "grep start_sha in /Users/manta/source/repos/manta/squadron/src/squadron/replay/history_free_sandbox.py"
  - "grep \\.format\\(|os\\.path\\. in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep required_inputs|optional_inputs in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep replay_record_id\\(|build_plan\\(|replay_one\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep ProducerOutcome|GradeAbsence|CaseKind\\.|case CaseKind in /Users/manta/source/repos/manta/squadron/src"
  - "grep dict\\[(CaseKind|GradeAbsence|ProducerOutcome)|: \\{CaseKind|CaseKind\\.(FIX|SLICE)\\s*:|case CaseKind\\.|case GradeAbsence\\.|case ProducerOutcome\\.|UnregisteredCaseKind in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep line-length|^\\[tool\\.ruff in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep ^.{101,}$ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep others = \\[|_UV, \"--version\"|history\\.__enter__\\(\\) in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep effective_cwd\\s*=|cwd=cwd|execute_pipeline\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep merged_params|definition\\.params|init_run\\(|\\.params\\b.*= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def init_run|def save_run|params=params|\"params\":|params=dict|self\\.params|state_params|\\.params =  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep \\.params\\.items\\(\\)|definition\\.params|default_params|_merge_defaults|with_defaults|\\bparams = \\{\\*\\* in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep \"params\"|update\\(\\{.?params|\\.params\\s*=|params=merged in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep harness_env=dict\\(os\\.environ\\)|def _docker\\(|def remove_run_containers|def _remove_container\\(|pull_timeout_s|ISSUE_FILE_PARAM|issue-file in /Users/manta/source/repos/manta/squadron/src"
  - "grep harness_env=dict\\(os\\.environ\\)|def _docker\\(|def remove_run_containers|def _remove_container\\(|pull_timeout_s in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ISSUE_FILE_PARAM\\b|issue-file|issue_file in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep testbed|TestbedRelay|ContainerSandbox|container_sandbox|public_runner|PublicCaseRunner in /Users/manta/source/repos/manta/squadron/tests/load"
  - "grep def test_|pytest\\.mark\\.|RELAY_REQUEST_TIMEOUT_S|RELAY_POLL_INTERVAL_S in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_testbed_relay.py"
  - "grep to_thread|run_in_executor|async def execute|def _fix_commit|def _stage_and_commit|self\\._git|changed_paths\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/commit.py"
turns: 50
promptTokens: 7557752
cachedTokens: 6900260
cacheWriteTokens: 657450
completionTokens: 98933
durationSeconds: 445.3
costUsd: 1.527544
runId: run-20261202-p6-9106bd8b
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`--retry-harness` deletes harness-absent grades outside the `--case` selection"
    location: "src/squadron/benchmark/public_grade_plan.py:137"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "A missing review model is replaced by the alias and persisted as `reviewer_model`"
    location: "src/squadron/benchmark/replay_review_loop.py:56"
  - id: F003
    severity: concern
    category: consistency-rot
    summary: "`.format()` and `os.path` in new code against the project's idioms"
    location: "src/squadron/benchmark/testbed_relay.py:133"
  - id: F004
    severity: concern
    category: error-handling-observability
    summary: "`_sweep_containers` uses `run_command` with a missing `cwd` argument, but `_remove_container` ignores exceptions from `run_command` beyond PROCESS_FAILURES"
    location: "src/squadron/benchmark/sandbox.py#_sweep_containers"
  - id: F005
    severity: concern
    category: correctness
    summary: "Leak-scan facts for public cases use `case.kind is CaseKind.PUBLIC` only in one of two code paths"
    location: "src/squadron/benchmark/leak_rule_source.py#rules_for"
  - id: F006
    severity: concern
    category: correctness
    summary: "`_default_diff_to_first_head` only checks truthiness of the first head"
    location: "src/squadron/pipeline/actions/review.py#_default_diff_to_first_head"
  - id: F007
    severity: concern
    category: consistency-rot
    summary: "`replay_one` signature line exceeds the 88-character limit"
    location: "src/squadron/benchmark/replay_one.py"
  - id: F008
    severity: note
    category: error-handling-observability
    summary: "`preflight` does not check the exit status of `uv --version`"
    location: "src/squadron/benchmark/public_harness.py:413"
  - id: F009
    severity: note
    category: architectural-decay
    summary: "One clause in the cross-config pair filter can never be true"
    location: "src/squadron/benchmark/report_public.py:216"
  - id: F010
    severity: note
    category: consistency-rot
    summary: "The dataset export reuses the pull timeout's name"
    location: "src/squadron/benchmark/public_import_set.py:54"
  - id: F011
    severity: note
    category: architectural-decay
    summary: "The container build calls another class's `__enter__` by hand"
    location: "src/squadron/benchmark/container_sandbox.py:245"
  - id: F012
    severity: pass
    category: correctness
    summary: "A `slice: None` in the review config is inert"
    location: "src/squadron/pipeline/actions/review.py:296"
  - id: F013
    severity: pass
    category: correctness
    summary: "Real loop-on runs carry `review-model` and `max-revisions` in their state"
    location: "src/squadron/cli/commands/run.py:201"
  - id: F014
    severity: pass
    category: correctness
    summary: "`REVIEW_FAILED` is classified after the `state is None` guard"
    location: "src/squadron/benchmark/replay_outcome.py:193"
---

# Review: code — slice 429

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $1.1078 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.4197 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | FAIL | src/squadron/benchmark/testbed_relay.py | No load test for the threaded testbed relay or the container sandbox |
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/benchmark/public_harness.py | Several new modules run well past the ~300-line guide, and `public_harness.py` covers many responsibilities |
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/benchmark/public_grade_docker.py:74 | Docker plumbing is written four times, and the program name is defined in three places |
| haiku | architectural-decay | CONCERN | src/squadron/benchmark/container_sandbox.py\#_check_clean | Duplicate `_check_clean` tracked-file check duplicates `require_mode_only` logic style |
| haiku | test-debt | CONCERN | tests/benchmark/test_bench_plan_ids.py\#test_producer_only_id_is_the_id_made_before_arms_existed | Test hard-codes a benchmark id that depends on the exact hash of arm-less plan input |

## Findings

### [CONCERN] `--retry-harness` deletes harness-absent grades outside the `--case` selection

`stale` is built from every grade of the benchmark whose absence class is HARNESS. It does not apply `options.case_ids`, and it also includes grades written under other grader digests. `case_ids` filters only `members`. `run_public_grading` in `src/squadron/benchmark/public_grade.py` then deletes all of `plan.stale_record_ids` unconditionally. So `sq benchmark grade <id> --retry-harness --case X` deletes the harness-absent grades of every other case and regrades none of them. The bound line prints `plan.evaluations`, which counts only members, so the operator sees a smaller number than what is deleted. The records return on the next plain grade run, which costs nothing, so the damage is recoverable. The deletion still goes beyond what the flag selected. `test_retry_harness_regrades_a_harness_absence_and_leaves_other_benchmarks` in `tests/benchmark/test_public_grade.py` never passes `case_ids`, so this path is untested. Filter `stale` by the selected cases (and the current grader, if that is the intended scope), and add a test with `case_ids` set.

Reviewer: haiku-xhigh

### [CONCERN] A missing review model is replaced by the alias and persisted as `reviewer_model`

`_model` returns the alias when neither `model` nor `requested_model` was recorded. It logs a WARNING, so it is not silent. But the value then goes into `ReviewLoopOutcome.reviewer_model` and is stored in the record. `sq benchmark replay show` and the report print it as the model. The project rule is "Never use silent fallback values. Fail explicitly with errors or obviously-placeholder values," and an alias is not an obviously-placeholder model name. Store `None` (the field becomes `str | None`) or a clear placeholder such as `"unrecorded"`, and have the report print that.

Reviewer: haiku-xhigh

### [CONCERN] `.format()` and `os.path` in new code against the project's idioms

The Python rules say "Prefer `f-strings` exclusively; avoid `.format()` or `%`" and use pathlib "for all file/path operations, not `os.path.join` or similar". The new code calls `.format()` at `testbed_relay.py:133` (`_WRAPPER_TEMPLATE.format`), `public_import_set.py:56`, `:69` and `:86` (`BOUND_LINE`, `RUN_OUT_MESSAGE`, `CANDIDATE_LINE`), and `public_import.py:364` (`GITHUB_REMOTE.format`). It uses `os.path.lexists` at `container_stage.py:54`. Use f-strings (the wrapper can be built by a function, with doubled braces) and `target.exists() or target.is_symlink()`.

Reviewer: haiku-xhigh

### [CONCERN] `_sweep_containers` uses `run_command` with a missing `cwd` argument, but `_remove_container` ignores exceptions from `run_command` beyond PROCESS_FAILURES

`_sweep_containers` and `_remove_container` both call `run_command(runner, ..., None)`, which is correct for the signature, but `_sweep_containers` is documented "Never raises" and only catches `PROCESS_FAILURES`. Any other exception from the runner (for example a `ValueError` from a malformed docker listing, or a `ProcessIdentityUnresolvable` from `is_orphan`/`read_lock`) escapes the sweep and aborts the orphan cleanup that runs before every production benchmark. The docstring promise is not enforced.

Reviewer: haiku

### [CONCERN] Leak-scan facts for public cases use `case.kind is CaseKind.PUBLIC` only in one of two code paths

`rules_for` dispatches to `_public_rules` only when `case.kind is CaseKind.PUBLIC`, and `check_public_facts` is called separately from the CLI. If `rules_for` is reached for a public case from any path that does not run `check_public_facts` first, `public_leak_facts` raises `BenchmarkRefusal` mid-replay rather than at planning. The planning order in `benchmark_run.py` is correct today, but the invariant is not enforced at the type level.

Reviewer: haiku

### [CONCERN] `_default_diff_to_first_head` only checks truthiness of the first head

The condition `if not names_a_subject and takes_diff and first_head:` treats an empty-string first head as absent, which is intended, but `params.get(key) is not None` for the subject keys treats an empty string as a named subject. A pipeline passing `slice: ""` suppresses the first-head default silently, producing a review with no diff at all and no warning.

Reviewer: haiku

### [CONCERN] `replay_one` signature line exceeds the 88-character limit

The `environment_failed_record(...)` call in the `except` branch and the docstring of `replay_one` are over the 88-character project limit. Minor, but ruff E501 will flag them in CI.

Reviewer: haiku

### [NOTE] `preflight` does not check the exit status of `uv --version`

The Docker check just above raises on a non-zero exit. The `uv` check handles only a missing program and a timeout, so a broken `uv` passes preflight and fails later at the export. Check `returncode` the same way.

Reviewer: haiku-xhigh

### [NOTE] One clause in the cross-config pair filter can never be true

`a[0][1] is b[0][1]` is true only when two rows share an arm. Within one config, `itertools.combinations` never yields two rows with the same arm, so that clause is unreachable for same-config pairs. For different configs the first clause already holds. The filter is therefore equivalent to `a[0][0] != b[0][0]`. Simplify it to that.

Reviewer: haiku-xhigh

### [NOTE] The dataset export reuses the pull timeout's name

`deps.export(..., deps.pull_timeout_s)` passes the pull timeout to the dataset export. The config key `benchmark.public_pull_timeout_s` documents that both are bounded by it, so the behaviour is intended. But the field `PublicImportDeps.pull_timeout_s` (`public_import.py:97`) reads as pull-only. Rename it to cover both, or give the export its own field.

Reviewer: haiku-xhigh

### [NOTE] The container build calls another class's `__enter__` by hand

`_build_tree` calls `history.__enter__()` and relies on the inner sandbox's own failure cleanup. Nothing calls its `__exit__`, and the comment is the only record of who owns the tree's cleanup. Call the public build path directly, or extract a function that builds the history-free tree.

Reviewer: haiku-xhigh

### [PASS] A `slice: None` in the review config is inert

`slice` is not in `_INPUT_PASSTHROUGH_KEYS` (line 104). The slice branch tests `slice_param is not None` (line 303), so the always-written `None` skips slice resolution. The step's `None` also overrides the pipeline's own `slice` param in `merged_action_params` (`executor.py:1184`).

Reviewer: haiku-xhigh

### [PASS] Real loop-on runs carry `review-model` and `max-revisions` in their state

`_assemble_params` starts from `definition.params` (excluding "required") before the CLI overrides. `init_run` stores those params, so `review_loop_outcome` can read `review-model` and `max-revisions` from a real `fix-reviewed` run. The loop-summary tests set those params by hand, so I checked this path separately.

Reviewer: haiku-xhigh

### [PASS] `REVIEW_FAILED` is classified after the `state is None` guard

`classify_producer_run` returns early when `state is None` (line 174), so `_review_failed(state)` always gets a `RunState`. The cost-cap and pause checks come first, so they still outrank a review failure.

Reviewer: haiku-xhigh

### Run Digest

- Response length: 8641 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 50
- Tokens — prompt / cached / cache write / completion / reasoning: 7557752 / 6900260 / 657450 / 98933 / not computed
- Duration: 445.3 s
- Cost: $1.53
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
