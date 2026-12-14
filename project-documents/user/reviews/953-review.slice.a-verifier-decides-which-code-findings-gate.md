---
docType: review
layer: project
reviewType: slice
slice: a-verifier-decides-which-code-findings-gate
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: 4e4a5b5ad63c8bafa4447915a315aeda1134001b
reviewedBlob: 6429d738397000bd23813769babea61ed74f0dfa
reviewedBlobCurrent: false
parentBlob: 66fe2c229a458aca8ba4bef31a39c44a087864ed
parentBlobCurrent: true
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 80
injected:
  - key: input
    path: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
    chars: 27458
    sha256: 3cd048bbf5b45f6de3c7b3641f31c899a40c048dd504900a4ae8d2e451819d11
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/data/templates/comb.yaml"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/stage_run.py"
  - "src/squadron/recipes/kept_findings.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/recipes/dedupe_stage.py"
  - "src/squadron/recipes/comb_call.py"
  - "src/squadron/recipes/decisions.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/data/models.toml"
  - "project-documents/user/reference/review-recall-results/20261122-martian/e6.py"
  - "src/squadron/metrology/recall_run_models.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/benchmark/recall/recipe_dirs.py"
  - "src/squadron/benchmark/recall/real_work.py"
  - "tests/recipes/test_import_boundary.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh"
  - "src/squadron/review/persistence.py"
  - "src/squadron/recipes/recipe_search.py"
  - "src/squadron/cli/commands/benchmark_recall_report.py"
searches:
  - "list_files **/recipes/*.py in ."
  - "list_files **/metrology/recall_run_models.py in ."
  - "list_files project-documents/user/architecture/900-slices.maintenance-and-refactoring.md in ."
  - "list_files data/recipes/*.yaml in ."
  - "list_files data/templates/comb.yaml in ."
  - "list_files **/recipes/haiku-line-pass*.yaml in ."
  - "list_files **/templates/comb.yaml in ."
  - "grep 953|954|955|baseline|\\(d\\)|^4[5-7]\\. |review-precision|verifier in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep class StageKind|VERIFY|COMB|DEDUPE|class RecipeStage|class RequiredStage|class StageOutcome|config_failure|UNDECIDED in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class DedupeMember|class RecipeStage|kind:|member|repeat|finding_id|class RecipeReview|schema|SCHEMA|def to_dict|def recipe_hash in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/recipe_review_models.py"
  - "grep def validate_recipe_review|def check_recipe_members|class ReviewModelError|def is_valid|api_key_env|OPENAI_API_KEY|comb|omit it|allows_tools|tool_use|def _check|NoDiff|diff|no diff in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/model_ref.py"
  - "grep No gating findings|not gating|Not gating|NOT_GATING|parse_review|scans the whole|whole file|_FINDING|- \\\\\\[ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep sol-r|opus-high|haiku-xhigh|^\\[aliases|^\\[profiles|tool_use|api_key_env|^\\[[a-z-]+\\]$ in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep def is_valid|OPENAI_API_KEY|api_key_env|def model_allows_tools|def resolve_model_alias in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/user/reference/review-recall-results/**/ANSWERS.yaml in ."
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/** in ."
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/*.{py,sh,md,json,yaml} in ."
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/comb/**/* in ."
  - "list_files project-documents/user/reference/**/e6.py in ."
  - "list_files project-documents/user/reference/review-recall-cases.md in ."
  - "grep 389|verifier_agreement|combs_code|combs_design|code_review|opus-high in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/ANSWERS.yaml"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/comb/truth-*/*.json in ."
  - "grep 66%|19%|60 of 91|34 of 176|20261208|e6\\.py|e7\\.py in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "grep recipe_stage_slow_s|call_timeout_s in /Users/manta/source/repos/manta/squadron/src"
  - "grep def _iter_records|ValidationError|except |_logger\\.warning|skip|WARNING in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/store.py"
  - "grep SHIPPED|Known recipes|recipe_runner\\.call_comb|recipe_runner\\._run_comb|_run_comb|run_comb_stage|monkeypatch.*comb|comb_call|ReviewerOutcome\\(|list\\(StageKind\\)|len\\(SHIPPED|haiku-line-pass in /Users/manta/source/repos/manta/squadron/tests"
  - "grep STAGE_TEMPLATES|match .*\\.kind|case StageKind|StageKind\\.REVIEW:|\\[stage\\.kind\\]|kind\\]|assert_never in /Users/manta/source/repos/manta/squadron/src"
  - "grep ReviewerOutcome\\( in /Users/manta/source/repos/manta/squadron/tests/review/test_persistence.py"
  - "grep raw_output|\\.findings|def _resolve_feedback_prompt|def _resolve_prompt_from_prior_review|REVIEW_FINDINGS in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep def ingest|def .*ingest|parse_review_output\\(|read_review_file|def load_review in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files src/squadron/data/recipes/* in ."
  - "list_files **/anthropic_claude-sonnet-4.5/evaluations.json in /Users/manta/source/repos/manta/squadron"
  - "grep \"kept\" in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/comb/truth-sol-r/sentry-ge80528-haiku-xhigh-1.json"
  - "grep docs/PIPELINES|keep_categories|dedupe in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "list_files CHANGELOG* in /Users/manta/source/repos/manta/squadron"
  - "grep \"kept\": \\[\\s*[0-9\"] in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/comb/truth-sol-r"
  - "grep CONCERN|FAIL in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/out/sentry-ge80528-haiku-xhigh-1.json"
  - "grep \"kept\": \\[\\n\\s+\\S in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/comb/truth-sol-r"
  - "grep class RecipeReviewInfo|not_gating|stage_section|complete in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep StageKind\\b.*(len|set\\(|==|list\\()|\"dedupe\"|\\\"verify\\\"|schema.*StageKind|kind.*\\\"comb\\\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def run_key|def representative|len\\(group|len\\(g\\)|singleton|def parse_groups|def _parse|groups?\\.append|if len\\( in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/dedupe.py"
  - "grep \\bprivate\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def get_profile|load_recipe_refs|\"--recipe\"|'--recipe'|load_benchmark_recipes\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep REVIEW_CALL_TIMEOUT_KEY|call_timeout|wait_for|TimeoutError|timeout_s in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep REVIEW_CALL_TIMEOUT_KEY|REVIEW_RECIPE_STAGE_SLOW_KEY in /Users/manta/source/repos/manta/squadron/src"
  - "grep class ProviderTimeoutError|class ProviderError in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep martian-20261122|\\.config/squadron in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/setup.py"
  - "grep martian|sandbox|HOME|config|Path\\.home|expanduser in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/setup.py"
  - "grep WORK\\s*=|WORK =|Path\\( in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/setup.py"
  - "grep \"sandbox\": \"([^\"]{0,60}) in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/cases.json"
  - "grep \"CONCERN\"|'CONCERN'|CONCERN\\b.*FAIL in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
sectionsInDocument: 36
sectionsCovered: 36
effort: xhigh
turns: 81
promptTokens: 6371161
cachedTokens: 6078885
cacheWriteTokens: 292204
completionTokens: 145541
durationSeconds: 649.5
costUsd: 0.834895
costBasis: provider
runId: run-20261214-p4-7cac54b0
squadronVersion: 0.25.12
findings:
  - id: F001
    severity: concern
    category: plan-alignment
    summary: "D4 asks the verifier more than the plan's \"only whether the claim is true\""
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:164-167"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F002
    severity: concern
    category: plan-alignment
    summary: "The ten original cases get no recall or precision, against plan baseline (e)"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:214"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F003
    severity: concern
    category: verification
    summary: "The Value counts cannot be reproduced from the script the design cites"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:46"
  - id: F004
    severity: concern
    category: verification
    summary: "The walkthrough's first step may run the installed build, which cannot load the recipe"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:306-318"
  - id: F005
    severity: concern
    category: operability
    summary: "The D9 operator steps cannot run as written, and the copied scripts duplicate the 20261122 ones"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:212-214"
  - id: F006
    severity: concern
    category: proportionality
    summary: "The design is heavier than a maintenance slice; these parts can be cut or deferred"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
  - id: F007
    severity: note
    category: design-accuracy
    summary: "Decision numbering skips D6"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:176-186"
  - id: F008
    severity: note
    category: under-specification
    summary: "The Recipe hash and its key ordering are not specified"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:100"
  - id: F009
    severity: note
    category: under-specification
    summary: "Disputed findings for a repeated reviewer are keyed by finding id only"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:127"
  - id: F010
    severity: note
    category: under-specification
    summary: "The D4 kind-branch list omits a dict keyed by StageKind"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:169-172"
  - id: F011
    severity: note
    category: under-specification
    summary: "Serial verify chains add latency, and the design does not say why"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:160"
  - id: F012
    severity: note
    category: under-specification
    summary: "The join from a verifiable finding to its dedupe group is not named"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:117"
  - id: F013
    severity: note
    category: under-specification
    summary: "The disputed table has no heading when there are no category rows"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:202"
  - id: F014
    severity: note
    category: maintainability
    summary: "recipe_merge.py will pass the ~300-line guideline"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:107"
  - id: F015
    severity: note
    category: testing
    summary: "No test line covers a build older than this slice reading a verify record"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:264"
---

# Review: slice — slice 953

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] D4 asks the verifier more than the plan's "only whether the claim is true"

Plan entry 46, baseline (a) (900-slices line 520), requires that "the verifier is asked only whether the claim is true of the changed code, as the shipped comb is." D4 sends the `comb` template byte for byte. That template asks a second question. Its KEEP needs "a behavior defect in code the change added or changed," and its DROP covers "not a behavior defect (style, naming, comments, documentation, missing tests, code structure …)" (`src/squadron/data/templates/comb.yaml:16-27`). Line 38 of the design says the same. The template's own header calls it "truth-only" (comb.yaml:2), which is why the two readings diverge. The design should either state that it departs from baseline (a) and why, or send the truth-only question the plan names.

### [CONCERN] The ten original cases get no recall or precision, against plan baseline (e)

Baseline (e) (900-slices line 520) requires the recipe to be scored "on the public benchmark set and on the ten original cases," with "the slice records recall, precision and each real finding it moved out of the gate." Line 214 leaves the hit column to the Project Manager and says "the slice does not wait for it." Recall and precision for those ten cases come from that column, so the slice as designed records neither. Success criterion line 291 covers recall and precision only "for both entries," and those are the public-set entries. Either the ten cases get the same judged hit measure as the public set, or the plan's requirement changes. As written, the plan's requirement is unmet and no criterion would catch it.

### [CONCERN] The Value counts cannot be reproduced from the script the design cites

Line 46 says the counts are "recounted per finding for this design, as `e6.py` counts them." But `e6.py:16` pools findings with severity in `("CONCERN", "FAIL")`, and RESULTS.md:129 gives its population as 230 findings. The design's table is CONCERN-only (172 sent). None of the 20261122-martian scripts pools CONCERN alone (`e4.py:14`, `comb.py:16`, `convert.py:11`, `e6.py:16` all include FAIL), and the design cites no CONCERN-only script. So the 172/50/117/5 row and the 31/49/26 dispute rows cannot be traced to a cited file. The D2 figures do check out: RESULTS.md:276 gives 60 of 91 and RESULTS.md:315 gives 34 of 176. D2's statement that FAIL "was not measured separately under a verifier" (line 150) is also loose, because e6 pools FAIL with CONCERN and the same data can split it by severity. Cite the filter's script or add it to the results folder, and say the population is CONCERN-only, not e6.py's.

### [CONCERN] The walkthrough's first step may run the installed build, which cannot load the recipe

Line 212 says "the installed `sq` predates the verifiers key and cannot load the recipe." Line 306 says to run "from the slice branch's checkout," but steps 1 and 3 (lines 310, 316) call a bare `sq`. Unless the checkout's `sq` is what runs, step 1 is refused with "no recipe named haiku-line-pass-verified." The design does not say how the checkout's entry point is invoked. Name it in the walkthrough.

### [CONCERN] The D9 operator steps cannot run as written, and the copied scripts duplicate the 20261122 ones

Three problems:
- The new `<date>-verify/` copy of `run_review.sh` reads `$here/cases.json` (run_review.sh:10) and writes `$here/out/` (:8) and `$here/logs/` (:25) beside itself. Line 212 does not say whether those are copied, linked, or pointed back at `20261122-martian/`. As written, the first case fails.
- Prerequisites (line 84) and Special Considerations (line 365) put the sandboxes at `~/.config/squadron/martian-20261122/`, and say `20261122-martian/setup.py` rebuilds them. `setup.py` takes its target directory from `sys.argv[1]` (setup.py:8) and rewrites `cases.json` (setup.py:54). Running it with no argument fails, and the design does not give the argument. The recorded sandboxes are under `/private/tmp/.../scratchpad/` (cases.json:4), not `~/.config/squadron/`.
- Copying two scripts duplicates the runner and converter logic, which the general rules forbid. The two changes (take `sq` from a variable, and save the review file instead of `--no-save`) are small parameters on the existing scripts.

### [CONCERN] The design is heavier than a maintenance slice; these parts can be cut or deferred

The document has nine decisions, 13 module rows, nine implementation steps, 24 test-case lines, and a measurement of 50 PR runs, a judge pass and ten hand-run cases, at effort 3/5. The architecture asks for "lighter-weight" maintenance slices (900-arch line 41). Cuts:
1. The real-work row flag (D10, lines 220; `RealWorkRow.flags`, `real_work.py:49-55`). Plan entry 46 does not require it, and line 74 already gives disputed-count reporting to slice 955. Keep the case-set refusal at line 219, because it prevents wrong scoring.
2. Restated material: Overview lines 36-40 repeat the plan entry, Value lines 46-55 restate RESULTS.md, Patterns lines 224-225 repeat D3 and D4, and Interfaces Required lines 88-91 repeat the Architecture table. Keep one sentence and a pointer for each.
3. The copied D9 scripts (see the D9 finding), which should become parameters.
4. Walkthrough step 2 repeats the key-refusal test line (328). Keep the walkthrough for the real-run checks.

Keep the pre-run key check (D5). It fails explicitly rather than at call time, which the general rules require. Keep the two-entry public judge too, since it isolates the verifier's effect.

### [NOTE] Decision numbering skips D6

The decisions run D1–D5 and then D7. Renumber them or note the gap.

### [NOTE] The Recipe hash and its key ordering are not specified

`Recipe` defines an explicit `__hash__` over its fields (`recipes/recipe.py:106-118`). The Recipe row adds `verifiers` but does not mention `__hash__`, so two recipes that differ only in verifiers hash equal. That is legal, but it should be added. Also, `recipe_hash` sorts `keep_categories` (recipe_record.py:115-117). A verifier list is an ordered chain, so the design should say it is written in order, so that the sorted pattern is not copied.

### [NOTE] Disputed findings for a repeated reviewer are keyed by finding id only

The state section derives disputed findings from "the DROP decisions of a reviewer run's last verify stage," with decisions keyed by finding id (F1…). A recipe can repeat one reviewer (`repeat: 2`) with no dedupe, and with `verifiers` it is still valid. Two runs both have an F1. The design neither refuses that combination nor says the derivation is keyed by (reviewer, repeat). Each `RecipeStage` carries `repeat` (recipe_review_models.py:54-55), so the key exists. Add it to the derivation and add a test line.

### [NOTE] The D4 kind-branch list omits a dict keyed by StageKind

D4 names `stage_alias` and `planned_stages` as the functions that must treat VERIFY as COMB. `benchmark/recall/stage_identity.py:30` keys `STAGE_TEMPLATES` by `StageKind` with only REVIEW and COMB, and line 48 indexes it directly. A verify record that reached it would raise `KeyError`. The case-set path refuses verifiers (D10), so this is unreachable today. Add the entry, or state that the case-set path never sees VERIFY.

### [NOTE] Serial verify chains add latency, and the design does not say why

D3 says the verify chains "run one after another," and that `_run_chains` is unchanged. It gives no reason. The existing runner runs reviewer chains concurrently (`recipe_runner.py:110-128`). Serial verify means up to four calls (two reviewer runs times two verifiers). Each is capped by `review.call_timeout_s`, which defaults to 3600 s (`config/keys.py:298`). Say whether the reviewer runs' verify chains are concurrent, and give the worst-case wait for the shipped recipe.

### [NOTE] The join from a verifiable finding to its dedupe group is not named

D2's rule (not in an OK dedupe group) needs `RecipeStageResult.groups` joined to each reviewer run's finding ids. `recipe_merge._kept` already does this with `run_key` (recipe_merge.py:96-101; dedupe.py:39-41). Name that join so `verifiable` does not reimplement it. The rule itself is sound: `parse_groups` refuses any group with fewer than two labels or from a single run (dedupe.py:126-129), so "in a group" means "both reviewers raised it."

### [NOTE] The disputed table has no heading when there are no category rows

`_not_gating_table` returns no lines when the category list is empty (recipe_merge.py:191-192), so "### Not gating" is written only with category rows. A review whose only not-gating findings are disputed needs that heading from the new table's code. This is not a parse risk, since the table sits in the Recipe section outside the Findings scan, but the design does not say so.

### [NOTE] recipe_merge.py will pass the ~300-line guideline

`recipes/recipe_merge.py` is about 280 lines. The VERIFY branch, the disputed table and the count change add roughly 35–40 lines, which passes the ~300-line guideline. Name the split now, for example the table renderers in their own module.

### [NOTE] No test line covers a build older than this slice reading a verify record

Line 264 states the behavior. `MetrologyStore._iter_records` catches `ValueError`, which covers pydantic's `ValidationError`, and skips the record with one WARNING per file (store.py:216-232). The store is shared by every build on a machine, so this is normal use, and the older build's `--real-work` table quietly leaves those reviews out. Add a Test Cases line for it.

### Run Digest

- Response length: 27079 chars
- Response is newline-free: no
- Tool calls made: 80
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 81
- Tokens — prompt / cached / cache write / completion / reasoning: 6371161 / 6078885 / 292204 / 145541 / not computed
- Duration: 649.5 s
- Cost: $0.83 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 15
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 15
- Finding-shaped matches — surviving validation: 15

## Resolution

- D4 asks the verifier more than "only whether the claim is true": kept the prompt; D4 now says plan baseline (a) names the shipped comb, that it is the only verifier prompt measured, and that it is sent whole rather than narrowed.
- Ten original cases get no recall or precision: changed. D8 has the implementing agent apply the runbook's hit rule and labels; RESULTS.md records recall and precision with and without the disputed findings, marked as agent-labelled. The success criterion now names both case sets.
- Value counts cannot be reproduced: added `20261122-martian/e10.py`, which prints the table's CONCERN block; Value cites it. D2's FAIL sentence now gives the FAIL counts from the same script (58 sent, 3 disputed by both).
- Walkthrough may run the installed build: the walkthrough commands are `uv run sq`, with one line saying why.
- D9 operator steps and copied scripts: no script is copied. `run_review.sh` gains `SQ` and `REVIEW_SAVE`, `convert.py` gains an option for the "Disputed" rows, outputs go in the existing `out/` and `logs/`, and results are a dated section of the existing RESULTS.md. The sandbox location is corrected to `cases.json`, and the `setup.py` argument is given.
- Design heavier than a maintenance slice: cut the Patterns section, reduced Interfaces Required to a pointer, cut walkthrough step 2, and removed the copied scripts. Rejected cutting the real-work row flag: the previous review asked for it, and without it a verified row counts disputed findings as kept with no sign of it.
- Decision numbering skips D6: renumbered D7 to D10 as D6 to D9; references and the DEVLOG entry follow.
- Recipe hash and key ordering not specified: no change; a note asking for added material.
- Disputed findings keyed by finding id only: no change; State Management already derives them per reviewer run.
- D4 kind-branch list omits a dict keyed by StageKind: no change; D9 refuses `verifiers` on the case-set path, so no verify stage reaches it.
- Serial verify chains add latency: no change; a note asking for added material.
- Join from a verifiable finding to its dedupe group not named: no change; left to the task breakdown.
- Disputed table has no heading without category rows: no change; left to the task breakdown.
- recipe_merge.py will pass the ~300-line guideline: no change; left to the task breakdown.
- No test line for an older build reading a verify record: no change; the behavior is existing store code this slice does not alter.

