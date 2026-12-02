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
reviewedSha: a21297bd6a1afbe0c1b0c532ef87c4fdc4971556
reviewedBlob: e61ad36dfcacbcbd40436b28104c944893694b9b
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/benchmark/bench_plan.py"
  - "src/squadron/benchmark/container_sandbox.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/cli/commands/commit_run.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/data/pipelines/implement.yaml"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/benchmark/fix_case_runner.py"
  - "src/squadron/data/pipelines/review.yaml"
  - "src/squadron/benchmark/confinement.py"
  - "src/squadron/benchmark/case_runners.py"
  - "src/squadron/benchmark/public_runner.py"
  - "src/squadron/benchmark/public_import.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/benchmark/public_harness.py"
searches:
  - "list_files src/squadron/benchmark/public_*.py in /Users/manta/source/repos/manta/squadron"
  - "grep CommitSubject\\.|FIX_REVISION|fix-revision in /Users/manta/source/repos/manta/squadron/src"
  - "grep RUN_FIRST_HEAD|merged_params in /Users/manta/source/repos/manta/squadron/src"
  - "grep def init_run|params=|\\.params\\b in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep max-revisions|review-model in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep init_run\\(|update_params|params=merged|params=params|record_first_head in /Users/manta/source/repos/manta/squadron/src"
  - "grep params=|\\\"params\\\"|\\.params\\[|params_for_state|with_params|params:\\s*dict in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep def narrow_for_params|def producer_only_record in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \\.params\\.items\\(\\)|definition\\.params|\\.params\\.get\\(|defaults in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep ActionType\\.REVIEW|\"review\"|REVIEW_KEY|\\\"slice\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/phase.py"
  - "grep def iter_records|def list_records|def load_record|def _iter in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep line-length|line_length|\\[tool\\.ruff\\] in /Users/manta/source/repos/manta/squadron"
  - "grep _diff_ref\\( in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/replay_one.py"
  - "grep \"rm\", \"-f\"|\"rm\", self\\._stage_container|def _remove_containers|if not self\\._remove_containers|if self\\._remove_containers|def run_checked|raise SandboxError\\(f\"\\{command\\} failed|self\\._docker\\(\"rm\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _logger\\.warning\\(\"harness report|return None$|_logger\\.warning\\(\"docker image inspect|except \\(ProcessTimedOutError, ProcessNotFoundError\\)|except \\(OSError, ValueError, KeyError, TypeError\\) in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep def rules_for|def _public_rules|return build_leak_rules\\(|return self\\._public_rules in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/leak_rule_source.py"
  - "grep \\\"slice\\\"|SLICE_PARAM|\\bslice\\b.*params|params\\[\\\"slice\\\"\\]|in context\\.params in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep def qualify_candidate|stored = deps\\.store\\.qualifications_for_candidate|return sorted\\(stored|deps\\.store\\.write_qualification|def _requalified_again|self\\._store\\.write_qualification\\(record\\) in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep def _stage_and_commit|literal_paths: bool|def writer_models|required_inputs: |optional_inputs: |class ReviewTemplate in /Users/manta/source/repos/manta/squadron/src"
  - "grep build_plan\\(|replay_one\\(|environment_failed_record\\(|replay_record_id\\( in /Users/manta/source/repos/manta/squadron/src"
  - "list_files tests/load/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep script\\(\"rm\"|def make_world|def test_leaving_by_exception|def test_a_failing_docker_rm_on_exit in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_container_sandbox.py"
  - "grep ^\\s*-\\s*review:|^\\s*review:\\s*\\{ in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep slice|params:|required in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
turns: 44
promptTokens: 8632284
cachedTokens: 7904319
cacheWriteTokens: 727919
completionTokens: 108511
durationSeconds: 485.4
costUsd: 1.669528
runId: run-20261202-p6-9106bd8b
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "Container sandboxes never remove their tree, home, output directory, or lock"
    location: "src/squadron/benchmark/container_sandbox.py:304"
  - id: F002
    severity: concern
    category: correctness
    summary: "A transient gold-evaluation rejection is stored, and import then never retries that candidate"
    location: "src/squadron/benchmark/public_runner.py:186"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "Recorded-absence conversions lack the justification the exception rule requires"
    location: "src/squadron/benchmark/public_harness.py:359"
  - id: F004
    severity: concern
    category: correctness
    summary: "`replay_one` ignores `arm` for `environment_failed_record` in the outer `except` path only partially; the `_finish` call changed positional order"
    location: "src/squadron/benchmark/replay_one.py:227-245"
  - id: F005
    severity: concern
    category: correctness
    summary: "`_default_diff_to_first_head` reads `RUN_FIRST_HEAD` but the executor only sets it via `setdefault`"
    location: "src/squadron/pipeline/actions/review.py:929-944"
  - id: F006
    severity: note
    category: other
    summary: "Standalone review steps stop inheriting the pipeline's `slice`"
    location: "src/squadron/pipeline/steps/review.py#ReviewStepType.expand"
  - id: F007
    severity: note
    category: architectural-decay
    summary: "Two leak-rule builders repeat the same argument list"
    location: "src/squadron/benchmark/leak_rule_source.py:148"
  - id: F008
    severity: note
    category: architectural-decay
    summary: "`replay_one._diff_ref` no longer reads its `case` argument"
    location: "src/squadron/benchmark/replay_one.py:98"
  - id: F009
    severity: note
    category: type-contract-debt
    summary: "`confinement_settings` suppresses a type error to add the network section"
    location: "src/squadron/benchmark/confinement.py:116"
  - id: F010
    severity: note
    category: consistency-rot
    summary: "`evaluate_gold` bounds the harness differently from grading"
    location: "src/squadron/benchmark/public_import.py#evaluate_gold"
  - id: F011
    severity: note
    category: consistency-rot
    summary: "`ContainerSandbox._check_clean` also does setup work"
    location: "src/squadron/benchmark/container_sandbox.py#_check_clean"
  - id: F012
    severity: note
    category: architectural-decay
    summary: "`public_harness.py` is well past the 300-line guideline"
    location: "src/squadron/benchmark/public_harness.py"
  - id: F013
    severity: note
    category: documentation-drift
    summary: "`sweep_benchmark_orphans` docstring and behaviour agree"
    location: "src/squadron/benchmark/sandbox.py:63-77"
  - id: F014
    severity: note
    category: type-contract-debt
    summary: "`CaseKindRunner.arms` is a Protocol property but `FixCaseRunner.arms` is a class attribute"
    location: "src/squadron/benchmark/case_runners.py:105-108"
---

# Review: code — slice 429

**Verdict:** FAIL
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $1.2423 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.4273 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/metrology/public_case_store.py\#_qualifications | Every public-store lookup scans all records, and each replay runs several of them |
| haiku-xhigh | test-debt | CONCERN | src/squadron/benchmark/testbed_relay.py\#TestbedRelay | The new relay and sandbox have no load-tier test |

## Findings

### [FAIL] Container sandboxes never remove their tree, home, output directory, or lock

`_stage_repository` removes the staging container right after `docker cp` (line 229). `_remove_containers` then runs `docker rm -f <sandbox> <stage>` (line 307), with the stage name already gone. Docker removes the containers that exist but exits non-zero when any name is missing. `run_checked` (src/squadron/replay/history_free_sandbox.py:63-77) raises `SandboxError` on that exit. `_remove_containers` catches it, logs a WARNING, and returns False. Both `__exit__` (line 203) and `_cleanup_after_failure` (line 330) then return before `_remove_files`.

On the normal path, every replay and every import candidate leaves its history-free tree copy, `.home`, `.out`, and `.lock` on disk, and logs a WARNING each time. Sweeps reclaim these only after the owning process exits. `PublicSandboxes.kept()` treats any tree still on disk as kept, so these leftovers would be reported as kept sandboxes. The failure path has the same defect, which contradicts the module docstring's ordered-cleanup promise.

The tests cannot see this. `make_world` answers every `rm` with success (tests/benchmark/test_container_sandbox.py:149), so the leftover tests pass only because the double never reports a missing name. The live test asserts the root is empty after exit (`test_container_sandbox_live.py`), which this path violates.

Fix: remove the two containers in separate calls, or check existence first, so a missing stage container is not an error. Make the double fail on a missing name, and add a test that asserts the tree, home, output directory, and lock are gone after a normal exit.

Reviewer: haiku-xhigh

### [CONCERN] A transient gold-evaluation rejection is stored, and import then never retries that candidate

`_requalified_again` writes its record unconditionally. The record can be a rejection that a retry would change, such as `GOLD_TIMEOUT` or `HARNESS_FAILED`. `qualify_candidate` (src/squadron/benchmark/public_import.py:211-213) returns any stored record for the candidate key before retrying, so that stored rejection settles the candidate for good. This breaks the invariant in `public_case_models.py`'s module docstring: only a qualified record or one of `FINAL_REJECTIONS` is stored. The tests use only `GOLD_NOT_RESOLVED`, which is final, so nothing catches it.

Fix: apply the same `FINAL_REJECTIONS` test before writing, and add a test where the requalification gold evaluation times out and a later import retries the candidate.

Reviewer: haiku-xhigh

### [CONCERN] Recorded-absence conversions lack the justification the exception rule requires

`_parse_report` catches `(OSError, ValueError, KeyError, TypeError)`, logs at WARNING, and returns `None` (lines 359-361). The caller records that as `grader_infra_failure`. `local_image_id` in src/squadron/benchmark/public_grade_docker.py:34-36 does the same for `docker image inspect` failures. The outcome is recorded, so nothing is silent. But the project's exception rule requires either a re-raise after ERROR logging or an inline comment explaining why swallowing is correct. Neither site has the comment.

Fix: add the justifying comment at each site.

Reviewer: haiku-xhigh

### [CONCERN] `replay_one` ignores `arm` for `environment_failed_record` in the outer `except` path only partially; the `_finish` call changed positional order

The `_finish` signature gains an `arm` parameter inserted between `sample` and `record_id`. The call site was updated to pass `arm` in that position (`_finish(deps, runner, case, config, sample, arm, record_id, sandbox, produced, files)`), so the positional order matches. The `environment_failed_record` calls were also updated consistently. No slip is visible here, but the positional-argument style makes this fragile; a keyword call would be safer. I am noting it only because a swapped `arm`/`record_id` would type-check silently (both are strings-or-enums with no runtime guard).

Reviewer: haiku

### [CONCERN] `_default_diff_to_first_head` reads `RUN_FIRST_HEAD` but the executor only sets it via `setdefault`

The helper checks `first_head = params.get(RUN_FIRST_HEAD)` and sets `inputs["diff"]` only when truthy. This is correct for the stated intent. However `_base_inputs` calls `_default_diff_to_first_head` before the block that normalises step-supplied bare refs (`normalize_diff_spec`). The comment says the bare sha "then goes through `normalize_diff_spec` like any step-supplied ref", which only holds if that normalisation runs on `inputs["diff"]` afterwards. I could not confirm that ordering from the diff alone, so treat this as a point to verify in the surrounding `_base_inputs` body.

Reviewer: haiku

### [NOTE] Standalone review steps stop inheriting the pipeline's `slice`

`expand` now always writes `slice` (`None` when the step has none), so a user pipeline's standalone `- review:` step no longer receives the pipeline's `slice` param. This is what slice 429 D4 intends. I checked the shipped pipelines in `src/squadron/data/pipelines`: every standalone review sets `slice` explicitly, except `fix-reviewed.yaml:35`, which is new and slice-less by design. Phase-level reviews are unaffected. Users who relied on inheritance will see a silent change, so note it in the release notes.

Reviewer: haiku-xhigh

### [NOTE] Two leak-rule builders repeat the same argument list

`rules_for` (lines 152-161) and `_public_rules` (lines 165-178) each call `build_leak_rules` with the same run-path arguments. They differ only in host identity and dataset path. Extract one builder that takes the identity fields.

Reviewer: haiku-xhigh

### [NOTE] `replay_one._diff_ref` no longer reads its `case` argument

The function now reads `sandbox.start_sha`, so `case` is unused. The caller at line 203 still passes it. Remove the parameter.

Reviewer: haiku-xhigh

### [NOTE] `confinement_settings` suppresses a type error to add the network section

`settings["sandbox"]["network"] = ...  # type: ignore[index]` hides a typing problem that strict pyright would otherwise report. Build the sandbox mapping with its network entry already in the literal, or annotate `settings`, so the suppression can go.

Reviewer: haiku-xhigh

### [NOTE] `evaluate_gold` bounds the harness differently from grading

Grading bounds a group at `suite_timeout_s × instances + install_timeout_s`. The gold path passes `suite_timeout_s` as both the per-instance and overall bound, so a gold run gets no install allowance. Align the two, or document why gold differs.

Reviewer: haiku-xhigh

### [NOTE] `ContainerSandbox._check_clean` also does setup work

Besides the tracked-file and status checks, `_check_clean` calls `self._environment.prepare()` and `self._out.mkdir()`. Move that setup into its own named step in the `__enter__` list, which already names each other step.

Reviewer: haiku-xhigh

### [NOTE] `public_harness.py` is well past the 300-line guideline

The file is 413 lines and combines row accessors, file writers, dataset export, harness evaluation, report parsing, container introspection, and preflight. The guideline is "where practical", so this is informational. Splitting out container introspection and preflight would be a natural first step.

Reviewer: haiku-xhigh

### [NOTE] `sweep_benchmark_orphans` docstring and behaviour agree

The docstring says that without `containers` no docker call is made. The code matches: `_sweep_containers` runs only when `containers` is true. No drift found.

Reviewer: haiku

### [NOTE] `CaseKindRunner.arms` is a Protocol property but `FixCaseRunner.arms` is a class attribute

A tuple class attribute satisfies a read-only property protocol, so this type-checks. No defect; noted for consistency with `pipeline`/`producer_step`, which are plain class attributes.

Reviewer: haiku

### Run Digest

- Response length: 8638 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 44
- Tokens — prompt / cached / cache write / completion / reasoning: 8632284 / 7904319 / 727919 / 108511 / not computed
- Duration: 485.4 s
- Cost: $1.67
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
