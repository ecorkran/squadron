---
docType: review
layer: project
reviewType: code
slice: a-verifier-decides-which-code-findings-gate
projectRules: [general.md, python.md, shell.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: b47b77039ca3d6a81e04b0592b364147f228951d
reviewedBlob: 40b2d3389bb03868a4c8b4a601ae92e7b0b69eb3
reviewedBlobCurrent: true
parentBlob: 058a01cf7821fa7ac91a68e44c8bda16d2eecea5
parentBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/verify_stage.py"
  - "src/squadron/recipes/stage_run.py"
  - "src/squadron/recipes/kept_findings.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/data/recipes/haiku-line-pass-verified.yaml"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/benchmark/recall/real_work.py"
  - "src/squadron/recipes/decisions.py"
  - "src/squadron/recipes/recipe.py"
  - "tests/recipes/test_stage_config.py"
  - "src/squadron/recipes/stage_config.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/setup.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/convert.py"
  - ".gitignore"
  - "project-documents/user/reference/review-recall-results/20261122-martian/batch.py"
  - "pyproject.toml"
  - "project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh"
  - "src/squadron/recipes/dedupe_stage.py"
searches:
  - "list_files **/haiku-line-pass*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep StageKind\\.(COMB|DEDUPE|VERIFY) in /Users/manta/source/repos/manta/squadron/src"
  - "grep def run_key|class DedupeMember|reviewer: str|class RunSources|RunSources = in /Users/manta/source/repos/manta/squadron/src"
  - "grep DedupeMember\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep def resolve_model_alias|def model_allows_tools|def get_profile|api_key_env|def load_dotenv|load_dotenv\\(|environ\\.get\\(profile|os\\.environ\\.get\\( in /Users/manta/source/repos/manta/squadron/src"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/* in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-cases/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep martian|review-recall|\\.part|out/|logs/|ruff|exclude|extend-exclude in /Users/manta/source/repos/manta/squadron"
  - "grep ten-cases-labels\\.json|ten-cases\\.json|recipe_sections\\.py in /Users/manta/source/repos/manta/squadron/.git/index"
  - "grep ten-cases-labels\\.json in /Users/manta/source/repos/manta/squadron/.git/index"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron"
  - "grep class ScriptedReviewCall|def __call__|def aliases|pop\\(|self\\._script|exhaust|IndexError|script\\[ in /Users/manta/source/repos/manta/squadron/tests/recipes/support.py"
  - "grep class Severity|CONCERN = |FAIL = |SCORED_SEVERITIES = in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep \"?(sol-r|opus-high)\"?\\s*[:=]|^\\s*(sol-r|opus-high):|sol-r:|opus-high: in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep not_combed in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep repeat|REPEAT|verifiers in /Users/manta/source/repos/manta/squadron/tests/recipes/test_verify_stage.py"
  - "grep sol-r|opus-high in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/{out,logs}/*verified* in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/*evaluations*.json in /Users/manta/source/repos/manta/squadron"
turns: 43
promptTokens: 2680960
cachedTokens: 2366204
cacheWriteTokens: 314722
completionTokens: 120483
durationSeconds: 521.2
costUsd: 0.525435
runId: run-20261214-p6-fa9c4b5a
squadronVersion: 0.25.12
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "run_review.sh deletes an existing review JSON before the re-run"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh:32"
  - id: F002
    severity: concern
    category: correctness
    summary: "convert.py --disputed sends disputed rows that ignore SEVERITIES and CATEGORIES"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/convert.py:45"
  - id: F003
    severity: concern
    category: correctness
    summary: "Verify-totals report crashes when no verify stage is present"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/recipe_sections.py:print_verify_totals"
  - id: F004
    severity: note
    category: documentation-drift
    summary: "RecipeStageResult.not_combed is documented for comb stages only"
    location: "src/squadron/recipes/recipe_outcome.py:60"
  - id: F005
    severity: note
    category: error-handling-observability
    summary: "A verifier skipped after an earlier failure is recorded as a successful stage"
    location: "src/squadron/recipes/stage_run.py:178"
  - id: F006
    severity: note
    category: correctness
    summary: "Real-work \"Kept\" counts disputed findings as kept"
    location: "src/squadron/benchmark/recall/real_work.py:89"
  - id: F007
    severity: note
    category: documentation-drift
    summary: "The saved Recipe section is the log tail, and the parser depends on the writer's literal format"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh:47"
  - id: F008
    severity: pass
    category: correctness
    summary: "Verify rule matches the D2, D3 and D5 design"
    location: "src/squadron/recipes/verify_stage.py:43-67"
---

# Review: code — slice 953

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 9 findings | $0.4956 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0295 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 3 → 3 findings | $0.0004 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/squadron/data/recipes/haiku-line-pass-verified.yaml:3 | Shipped verified recipe says both verifiers need OPENROUTER_API_KEY; opus-high does not |
| haiku-xhigh | test-debt | CONCERN | src/squadron/recipes/verify_stage.py:37-38 | No runtime test runs verify stages with a repeated reviewer |
| haiku | documentation-drift | CONCERN | src/squadron/benchmark/recall/recipe_dirs.py:14-17 | Benchmark refusal comment gives the wrong reason for refusing verifiers |

## Findings

### [CONCERN] run_review.sh deletes an existing review JSON before the re-run

Under REVIEW_SAVE, when the JSON exists and the `.md` does not, line 32 runs `rm -f "$out" "$md"` before `sq` starts. Removing `$md` prevents a stale section from pairing with a new JSON. Removing `$out` is not needed, because a successful run writes the new JSON anyway. If the re-run fails, for example out of credits, which is the case batch.py's STOP path exists for, the earlier paid-for review is gone and the script reports only NO OUTPUT. The header on line 2 ("Skips if the output exists") does not mention deletion. Remove only `$md`.

Reviewer: haiku-xhigh

### [CONCERN] convert.py --disputed sends disputed rows that ignore SEVERITIES and CATEGORIES

Gating findings are filtered by `ACTED_ON` and `categories` (lines 41-43), but the disputed rows added on line 45 are not. Disputed rows are always CONCERN, because `verifiable` sends only CONCERN (src/squadron/recipes/kept_findings.py:118-128). So with SEVERITIES=FAIL they still go in, and a CATEGORIES filter is ignored. With the defaults the output is correct. The Disputed table has Severity and Category columns, so the same filters can apply to those rows.

Reviewer: haiku-xhigh

### [CONCERN] Verify-totals report crashes when no verify stage is present

`print_verify_totals` computes `last = max(map(depth, stages))` with no default. If `texts` contain no verify rows, for example a batch of reviews from non-verified recipes, `max` raises `ValueError` on an empty sequence. The script then fails instead of reporting zero verify stages. Passing `default=0` to `max`, or returning early when `stages` is empty, would fix it.

Reviewer: haiku

### [NOTE] RecipeStageResult.not_combed is documented for comb stages only

The comment reads "Comb stages that failed". `run_decision_stage` also sets `not_combed=passed` for a failed verify stage (src/squadron/recipes/stage_run.py:202, 215). Nothing is affected today: `_counts` returns on the VERIFY branch before the not_combed check, and `_run_chain` reads only comb stages. The neighbouring fields were updated to "Comb and verify stages", and this one was missed.

Reviewer: haiku-xhigh

### [NOTE] A verifier skipped after an earlier failure is recorded as a successful stage

If verifier 1 fails, `sent` becomes empty. Verifier 2 then takes the empty-input path and records an OK stage reading "confirmed 0 / disputed 0 / undecided 0" (src/squadron/recipes/recipe_merge.py:141-148). The failure is still visible: verifier 1's row shows `harness_failure`, a "Failed stage" line appears, and the findings stay gating (covered by `test_a_failed_first_verifier_leaves_every_finding_gating`). But verifier 2's row reads like a decision made on nothing, not a call that never happened. Consider a distinct label for the skipped case.

Reviewer: haiku-xhigh

### [NOTE] Real-work "Kept" counts disputed findings as kept

`chain_counts` reads only comb stages, so for a verified recipe the Kept column includes findings the verifiers disputed. The row is flagged `disputed counted as kept`, and the flag is documented. Anyone comparing that column with the Recipe section will see a gap.

Reviewer: haiku-xhigh

### [NOTE] The saved Recipe section is the log tail, and the parser depends on the writer's literal format

Line 47 writes every line from the last "## Recipe" to the end of the log, not only the section that the comments on lines 5 and 39 describe. `recipe_sections.py` reads only tables with specific headers, so the extra text is harmless today. The parser also repeats the writer's literal format ("confirmed N / disputed N / undecided N", "not verified", the "Disputed by" header; `recipe_sections.py:30`, `:34`). No test ties the two together, so a change in `recipe_merge._counts` would break the scripts without any test failing.

Reviewer: haiku-xhigh

### [PASS] Verify rule matches the D2, D3 and D5 design

Only CONCERN findings that no dedupe group holds are sent (`verifiable`, kept_findings.py:118-128). Later verifiers see only the earlier DROPs (`apply_verifier`). A finding is disputed only when the last verifier answers DROP. A KEEP, a missing decision, or a failed stage leaves it gating, since a failed stage yields `{}` and `apply_verifier` then returns nothing. Grouped members are matched by `(reviewer, repeat)`, the same key the merge uses (recipe_merge.py:94-99). Only the `ProviderError` path is caught; other exceptions propagate.

Reviewer: haiku-xhigh

### Run Digest

- Response length: 5547 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 43
- Tokens — prompt / cached / cache write / completion / reasoning: 2680960 / 2366204 / 314722 / 120483 / not computed
- Duration: 521.2 s
- Cost: $0.53
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
