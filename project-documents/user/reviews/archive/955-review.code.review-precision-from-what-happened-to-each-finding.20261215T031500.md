---
docType: review
layer: project
reviewType: code
slice: review-precision-from-what-happened-to-each-finding
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: 7405da15b79c11c8491b7557fbe68890c4ab17fa
reviewedBlob: 7e3b36c6385063f868832bd2ecac40239536f354
reviewedBlobCurrent: true
parentBlob: 61118b2e28e8778c66be6c715c8aa295c100afd9
parentBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/pipeline/actions/review_outcomes.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/guarded_commit.py"
  - "src/squadron/pipeline/head_stamp.py"
  - "src/squadron/metrology/store.py"
  - "src/squadron/review/models.py"
  - "src/squadron/pipeline/actions/review_fold.py"
  - "src/squadron/review/coverage.py"
  - "src/squadron/review/section_coverage.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/review/addressed/screens.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/metrology/identity.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "commands/sq/monitor.md"
  - "src/squadron/pipeline/steps/dispatch.py"
searches:
  - "grep . in /Users/manta/source/repos/manta/squadron/src/squadron/review/outcomes"
  - "grep def (changed_paths|read_head|compute_diff_since|location_path|derive_project_id|resolve_store_dir)\\b|class (SchemaVersionError|RoundDiff|RunKey)\\b|RunKey\\s*=|def run_key|def iter_records|def load_record|def write_record|def delete_record in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ActionContext\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep merged_findings\\(|_diff_touches|finding_reviewers|outcome_store=|recipe_label\\(|\\[:8\\]|\\[:\\s*8\\] in /Users/manta/source/repos/manta"
  - "grep structured_findings|class StructuredFinding|class ReviewResult|class ReviewFinding|finding_reviewers|class RecipeReviewInfo in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep merged_findings\\(|_diff_touches|finding_reviewers|outcome_store=|recipe_label\\(|\\[:8\\]|\\[:\\s*8\\] in /Users/manta/source/repos/manta/squadron/src"
  - "grep [:\\s]*(IGNORE|select|line-length|extend-select|\\[lint\\]|\\[tool\\.ruff) in /Users/manta/source/repos/manta/squadron"
  - "grep replace\\(|recipe=|\\.findings\\s*=|findings= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep (apply_coverage|apply_section_coverage|check_coverage|coverage\\w*)\\(|from squadron\\.review\\.(coverage|section_coverage) import in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep merge_recipe\\(|def run_recipe|impose_|recipe_review_result|ReviewResult\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep SCORED_SEVERITIES|^class Severity|^class Verdict|_SCHEMA_VERSION\\s*=|SUPPORTED_SCHEMA|CURRENT_SCHEMA|model_validator|^from datetime|^from pathlib|^import|^from squadron\\.metrology in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \"response\"|\"template\":|\"template\"\\s*: in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "list_files tests/review/outcomes/**/* in /Users/manta/source/repos/manta/squadron"
  - "grep iter_records\\(|_iter_records\\(|schema_version= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep awaits_human|AGENT_QUESTION_KEY|pause in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep \"feedback\"|cast\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep awaits_human\\s*=\\s*True|awaits_human=True|awaits_human:\\s*bool\\s*=\\s*True in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep feedback|FEEDBACK|ActionType\\.|DispatchAction|execute\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/fix_prompt_run.py"
  - "grep sq review outcome (show|set)|^## Step [45]\\b in /Users/manta/source/repos/manta/squadron"
  - "grep def get_commands_source in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^from squadron\\.(pipeline|metrology|stats|recipes|cli)|^import squadron\\.(pipeline|metrology) in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep class DispatchFeedback|DispatchFeedback\\b.*=|FEEDBACK_KINDS|\"review\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _diff_touches|diff_touches|__all__ in /Users/manta/source/repos/manta/squadron"
  - "grep \"feedback\"|'feedback' in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep except \\(MetrologyIdentityError|except _RECORDING_ERRORS|^_RECORDING_ERRORS|def test_only_notes_opens|git\", \"remote\", \"add\"|def _store_errors|def stats_outcomes|FEEDBACK_PARAM =  in /Users/manta/source/repos/manta/squadron"
turns: 55
promptTokens: 4184173
cachedTokens: 3880985
cacheWriteTokens: 303136
completionTokens: 115148
durationSeconds: 498.3
costUsd: 0.589801
runId: run-20261215-p6-2c6b13ce
squadronVersion: 0.25.13
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "Reviews with nothing to record still warn when the repo has no project identity"
    location: "src/squadron/pipeline/actions/review_outcomes.py:237"
  - id: F002
    severity: concern
    category: consistency-rot
    summary: "The `\"feedback\"` param literal is still scattered; the new constant does not centralize it"
    location: "src/squadron/pipeline/actions/dispatch_rules.py:108"
  - id: F003
    severity: note
    category: architectural-decay
    summary: "The three error tuples and the CLI error handling are repeated"
    location: "src/squadron/cli/commands/stats.py:281"
  - id: F004
    severity: note
    category: error-handling-observability
    summary: "The swallowing handlers lack the inline justification the rules ask for"
    location: "src/squadron/pipeline/actions/review_outcomes.py:81"
  - id: F005
    severity: note
    category: correctness
    summary: "A batch diff review with no saved file can overwrite another item's record"
    location: "src/squadron/pipeline/actions/review_outcomes.py:269"
  - id: F006
    severity: note
    category: consistency-rot
    summary: "The \"Recipe\" table holds single-model aliases"
    location: "src/squadron/stats/outcome_report.py#_recipe_key"
  - id: F007
    severity: note
    category: other
    summary: "`stats.py` new command uses `datetime` and `Path` without visible imports"
    location: "src/squadron/cli/commands/stats.py#stats_outcomes"
  - id: F008
    severity: note
    category: consistency-rot
    summary: "Renamed `_diff_touches` to `diff_touches` may leave stale references"
    location: "src/squadron/review/addressed/verification.py:24"
  - id: F009
    severity: note
    category: type-contract-debt
    summary: "`RunServices` gains a required `outcome_store` field"
    location: "src/squadron/pipeline/run_services.py#RunServices"
---

# Review: code — slice 955

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 6 findings | $0.5594 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0304 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

## Findings

### [CONCERN] Reviews with nothing to record still warn when the repo has no project identity

`_save_or_delete` derives the project identity on line 237, before it checks `if not findings:` on line 240. In a repo with no git remote and no `metrology.project_id`, `derive_project_id` raises `MetrologyIdentityError`. `open_outcomes` catches it at line 81 and logs "not recorded". So a clean PASS, or a review with only NOTE findings, logs a WARNING in such a repo even though there was nothing to record. The identity is only needed to build the id for a delete, and no record can exist for a project without one, so the empty case can return before deriving it. The note-only test, `test_only_notes_opens_nothing_and_logs_nothing` (tests/pipeline/actions/test_review_outcomes_open.py:85), uses `project_repo`, which adds a remote. That leaves this path untested. Add a no-remote case that asserts no warning.

Reviewer: haiku-xhigh

### [CONCERN] The `"feedback"` param literal is still scattered; the new constant does not centralize it

The change adds `FEEDBACK_PARAM = "feedback"` (review_outcomes.py:53) and switches dispatch.py and executor.py to it. The literal remains at `dispatch_rules.py:108` (`params.get("feedback") is not None`, the same check the new code makes), `steps/dispatch.py:33, 90, 162, 165`, `steps/loop.py:44`, and `loop_resolve.py:74`. The project rule is to define a value used in comparisons once and reference it everywhere. Today a rename of the param would miss these sites silently. Move the constant to the dispatch param vocabulary and import it at each site.

Reviewer: haiku-xhigh

### [NOTE] The three error tuples and the CLI error handling are repeated

`(MetrologyIdentityError, MetrologyStoreError, OSError)` appears as `_RECORDING_ERRORS` (review_outcomes.py:59), in `_store_errors` (cli/commands/review_outcome.py:52), and inline in `stats_outcomes` (stats.py:281), which also repeats the echo-and-exit block. Export one tuple from `review_outcome_store.py` and use it in all three places.

Reviewer: haiku-xhigh

### [NOTE] The swallowing handlers lack the inline justification the rules ask for

The three `except _RECORDING_ERRORS` handlers (lines 81, 99, 125) log at WARNING and do not re-raise. The rules ask for an inline comment at a handler that swallows an exception, explaining why. The only rationale is at the constant (line 58) and in the module docstring. Put a one-line comment at each handler, or on `_not_recorded`.

Reviewer: haiku-xhigh

### [NOTE] A batch diff review with no saved file can overwrite another item's record

`_record_id` keys on the input files, falling back to the saved review files. A diff review has no input file. If its review was not saved, `targets` is empty, so every item of a batch in the same run, step and iteration gets the same record id. `store.save` then overwrites the earlier item without a warning. The comment at lines 267–268 assumes the saved file is always present, and nothing in the code checks that. Either fall back to a per-item key, or warn and skip when neither key exists.

Reviewer: haiku-xhigh

### [NOTE] The "Recipe" table holds single-model aliases

For a single-model review, the fallback return in `_recipe_key` uses the alias. Rows under the "Recipe" heading therefore show names such as `sonnet`, and the same rows repeat in the "Reviewer" table. The `stats outcomes` help says the report is "per recipe, reviewer and category". Keep single-model rows out of the recipe table, or rename the column to cover both kinds.

Reviewer: haiku-xhigh

### [NOTE] `stats.py` new command uses `datetime` and `Path` without visible imports

`stats_outcomes` calls `datetime.strptime` and `Path.cwd()`. The import hunks add only metrology, identity, outcome-store and report imports. `datetime` and `Path` would only be available if the file already imports them outside the shown hunks. Confirm both names are imported in the file.

Reviewer: haiku

### [NOTE] Renamed `_diff_touches` to `diff_touches` may leave stale references

The function is renamed to a public name, and `fix_check.py` imports the new name. Any other module or test that still imports or patches `_diff_touches` would break. The diff does not show the rest of the repository, so search for the old name.

Reviewer: haiku

### [NOTE] `RunServices` gains a required `outcome_store` field

Every existing `RunServices(...)` construction must now pass `outcome_store`. Constructors outside this diff would fail at runtime. Confirm there are none, or give the field a default.

Reviewer: haiku

### Run Digest

- Response length: 4992 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 55
- Tokens — prompt / cached / cache write / completion / reasoning: 4184173 / 3880985 / 303136 / 115148 / not computed
- Duration: 498.3 s
- Cost: $0.59
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
