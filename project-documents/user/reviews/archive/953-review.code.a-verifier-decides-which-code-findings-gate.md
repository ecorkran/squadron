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
reviewedSha: 94ee4b07befe38945df8a31a45065d23b9144cad
reviewedBlob: 40b2d3389bb03868a4c8b4a601ae92e7b0b69eb3
reviewedBlobCurrent: true
parentBlob: 058a01cf7821fa7ac91a68e44c8bda16d2eecea5
parentBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/squadron/recipes/verify_stage.py"
  - "src/squadron/recipes/kept_findings.py"
  - "src/squadron/recipes/stage_run.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/documents/frontmatter.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/recipes/dedupe.py"
  - "src/squadron/data/recipes/haiku-line-pass-verified.yaml"
  - "src/squadron/recipes/decisions.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/providers/auth.py"
  - "src/squadron/providers/profiles.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/benchmark/recall/real_work.py"
  - "src/squadron/data/models.toml"
  - "project-documents/user/reference/review-recall-results/20261122-martian/recipe_sections.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/setup.py"
  - "src/squadron/recipes/dedupe_stage.py"
searches:
  - "grep StageKind\\.COMB|kind is StageKind|kind == StageKind|kind != StageKind|kind in \\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep def run_key|def stage_label|def _cell|_ESCAPED|def plan_recipe|def get_profile|def resolve_model_alias|def model_allows_tools|api_key_env in /Users/manta/source/repos/manta/squadron/src"
  - "grep split\\(\"---\"|split\\('---'|startswith\\(\"---\"\\)|\\\"---\\\" in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/haiku-line-pass*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep split_document|parse_frontmatter|read_frontmatter|_FRONTMATTER_FENCE|_FRONTMATTER_DELIMITER|_HEADER_DELIMITER in /Users/manta/source/repos/manta/squadron/src"
  - "grep load_dotenv|dotenv|pydantic_settings|BaseSettings|os\\.environ\\[|os\\.environ\\.get\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^def run\\(|check: bool|base_local|^import|^from|sandbox in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/setup.py"
  - "grep ^import|^from|os\\.environ in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/batch.py"
  - "grep sol-r|opus-high in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep exclude|line-length|\\[tool\\.ruff|select|project-documents in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep extra=|model_config|ConfigDict|extra\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe.py"
  - "grep repeat|def test_|verifiers in /Users/manta/source/repos/manta/squadron/tests/recipes/test_verify_stage.py"
  - "grep verifiers|run_verify_stages in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\^- id: in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
turns: 37
promptTokens: 1894761
cachedTokens: 1631256
cacheWriteTokens: 263479
completionTokens: 91375
durationSeconds: 395.1
costUsd: 0.411819
runId: run-20261214-p6-fa9c4b5a
squadronVersion: 0.25.12
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`_REASON_TRIM` leading pattern lets a standalone hyphen run be stripped from the reason's start, not only markup"
    location: "src/squadron/recipes/decisions.py:38"
  - id: F002
    severity: note
    category: error-handling-observability
    summary: "A later verifier that was never asked records an OK stage with zero counts"
    location: "src/squadron/recipes/verify_stage.py:58-59"
  - id: F003
    severity: note
    category: performance-resource
    summary: "Verify stages run one reviewer run at a time"
    location: "src/squadron/recipes/verify_stage.py:30-39"
  - id: F004
    severity: note
    category: consistency-rot
    summary: "`batch.py` reads `REVIEW_CASES` differently from `run_review.sh`"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/batch.py:14"
  - id: F005
    severity: note
    category: correctness
    summary: "The Recipe-section reader runs past the section and can crash on an unexpected table"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/recipe_sections.py:10-20"
  - id: F006
    severity: note
    category: other
    summary: "The shipped verified recipe is not in the diff text I was given"
    location: "src/squadron/data/recipes/haiku-line-pass-verified.yaml"
  - id: F007
    severity: note
    category: consistency-rot
    summary: "`e12.py` parses case YAML with a regex"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/e12.py:18"
  - id: F008
    severity: pass
    category: correctness
    summary: "The frontmatter closing-fence fix covers every consumer of the block"
    location: "src/squadron/documents/frontmatter.py:19-22"
  - id: F009
    severity: pass
    category: correctness
    summary: "A verifier can dispute a finding only when every verifier it reached answered DROP"
    location: "src/squadron/recipes/verify_stage.py:51-67"
  - id: F010
    severity: note
    category: other
    summary: "Verify stage failure is recorded as `CONFIG_FAILURE` reason text that names the decider"
    location: "src/squadron/recipes/stage_run.py:_DECIDERS"
  - id: F011
    severity: note
    category: correctness
    summary: "Verify stage sends the shared `sent` list, so a later verifier's `reasons` dictionary may lose a finding"
    location: "src/squadron/recipes/verify_stage.py:_verify_run"
  - id: F012
    severity: note
    category: correctness
    summary: "`frontmatter.py` closing-fence regex and body slice agree on the fence length"
    location: "src/squadron/documents/frontmatter.py:_CLOSING_FENCE and split_document"
---

# Review: code — slice 953

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.3925 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0194 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/squadron/data/recipes/haiku-line-pass-verified.yaml:1-4 | Shipped recipe header misstates which findings verifiers can dispute and what they need |
| haiku-xhigh | test-debt | CONCERN | tests/recipes/test_verify_stage.py | No test runs a repeated reviewer through the verify stage |
| haiku | test-debt | CONCERN | tests/benchmark/recall/test_recipe.py (SHIPPED set hunk) | Test fixture reads a mismatched recipe name in the shipped-recipe comparison |

## Findings

### [CONCERN] `_REASON_TRIM` leading pattern lets a standalone hyphen run be stripped from the reason's start, not only markup

The new leading alternative `[.*_`-]+(?=[\s:–—]|$)` strips a run of `.`, `*`, `_`, `` ` ``, or `-` only when it is followed by whitespace, a separator, or end of string. That matches the stated intent of keeping an attached leading character. The test `("F3: KEEP -- double hyphen", KEEP, "double hyphen")` relies on the run `--` being followed by a space, which holds. The pattern is correct for the cases tested, but a reason that is only a dash run, such as `F3: DROP — --`, would yield an empty reason where the old pattern also yielded an empty one. This is a narrow edge, so I rate it a concern for coverage rather than a defect.

Reviewer: haiku

### [NOTE] A later verifier that was never asked records an OK stage with zero counts

When an earlier verifier fails or answers nothing to decide, `sent` becomes empty. `run_decision_stage` then records the next verifier as OK with no call (`src/squadron/recipes/stage_run.py:178-180`). The table shows `ok | confirmed 0 / disputed 0 / undecided 0`, the same row an all-KEEP run produces. The failed earlier stage is logged and listed, so nothing is silent, but the later row says it looked and found nothing. Consider a distinct reason for "not asked because no finding was left" when the cause is a failure.

Reviewer: haiku-xhigh

### [NOTE] Verify stages run one reviewer run at a time

`run_verify_stages` awaits each reviewer run's verifier chain in turn, while `_run_chains` runs review chains concurrently. The module docstring says this is intended, and it keeps stage order deterministic. The cost is wall time: a two-reviewer recipe with two verifiers makes up to four model calls in sequence. If latency matters, run the chains with their own `RecipeProgress` as `_run_chains` does, then merge in order. This is a trade-off to confirm, not a defect.

Reviewer: haiku-xhigh

### [NOTE] `batch.py` reads `REVIEW_CASES` differently from `run_review.sh`

`batch.py` uses `os.environ.get("REVIEW_CASES", "cases.json")`, while `run_review.sh` uses `${REVIEW_CASES:-cases.json}`. The docstring says the two read it "as run_review.sh reads them", but they differ when the variable is set and empty. `HERE / ""` is the directory itself, so `open(...)` raises `IsADirectoryError`, while the runner would use `cases.json`. Use `os.environ.get("REVIEW_CASES") or "cases.json"`.

Reviewer: haiku-xhigh

### [NOTE] The Recipe-section reader runs past the section and can crash on an unexpected table

`run_review.sh` saves `lines[starts[-1]:]`, which runs from the "## Recipe" line to the end of the log. The `.md` file therefore holds whatever the printed review contains after the section. `_rows` reads every table in that text, and `zip(columns, cells, strict=True)` raises `ValueError` on any table whose row width differs from its header. `convert.py`, `e11.py` and `e12.py` all call it. If the printed Findings section has an uneven pipe table, the measurement stops. Stop the reader at the next `##` heading, or skip rows whose width does not match the header.

Reviewer: haiku-xhigh

### [NOTE] The shipped verified recipe is not in the diff text I was given

Tests load this file, including `tests/benchmark/recall/test_recipe.py` and the "Known recipes" list in `tests/pipeline/test_classification.py`. The diff text omits it. I read the working-tree copy, and it exists. I cannot run git here, so I could not confirm it is committed at 14d0d52f. Run `git ls-files src/squadron/data/recipes/haiku-line-pass-verified.yaml` at that commit. If it is untracked, these tests fail on a clean checkout.

Reviewer: haiku-xhigh

### [NOTE] `e12.py` parses case YAML with a regex

`re.findall(r"^- id: (\S+)", ...)` reads the bug ids, although `yaml` is already a project dependency (`src/squadron/documents/frontmatter.py` imports it). A quoted id such as `- id: "x"` keeps its quotes, and the mismatch surfaces only as a "bad label" error. Use `yaml.safe_load`. Ruff excludes this directory (`pyproject.toml`, `extend-exclude`), so nothing else flags it.

Reviewer: haiku-xhigh

### [PASS] The frontmatter closing-fence fix covers every consumer of the block

`_CLOSING_FENCE` requires `---` on a line of its own. The verdict gate (`src/squadron/events/builtin/review_verdict_gate.py:121`), `convergence.py:134`, `pack_layouts.py:134`, `parse_frontmatter` and `update_frontmatter` all go through `split_document`. The other fence readers (`src/squadron/review/task_gate.py:123-126`, `src/squadron/replay/judge.py:68-71`, `src/squadron/metrology/preemption.py:231`) compare whole stripped lines, so they never had the substring bug. The dashes-in-value and CRLF cases are in the parametrized test.

Reviewer: haiku-xhigh

### [PASS] A verifier can dispute a finding only when every verifier it reached answered DROP

`apply_verifier` (`src/squadron/recipes/kept_findings.py:131-141`) requires an explicit DROP. A failed stage yields `{}`, which empties the set. A missing decision leaves the finding in `kept`. Disputed ids are removed from `kept`, and `reasons` records only verifiers that were asked the finding. Dedupe-grouped and FAIL findings never reach a verifier. Failed stages log at WARNING through `StageRun.record`.

Reviewer: haiku-xhigh

### [NOTE] Verify stage failure is recorded as `CONFIG_FAILURE` reason text that names the decider

`_DECIDERS` maps `StageKind.VERIFY` to `"verifier"`. The lookup `_DECIDERS[required.kind]` is only reached on the parse-failure path, and `run_decision_stage` is also called for COMB, so both kinds are covered. No defect is visible in the hunk.

Reviewer: haiku

### [NOTE] Verify stage sends the shared `sent` list, so a later verifier's `reasons` dictionary may lose a finding

In `_verify_run`, `reasons` is keyed on the ids of the first `sent`. Each later loop iteration appends to `reasons[finding.finding_id]` for each finding in the narrowed `sent`. Since `sent` only shrinks, every key exists, so no `KeyError` arises. A finding whose decision is missing from `decisions` would raise `KeyError` at `decisions[finding.finding_id]`, because `apply_verifier` keeps it only when a DROP is present, which means its decision exists. This is consistent. No defect is visible.

Reviewer: haiku

### [NOTE] `frontmatter.py` closing-fence regex and body slice agree on the fence length

`_CLOSING_FENCE` matches `^---[ \t\r]*$` with MULTILINE. The body is sliced from `closing.start() + len(_FENCE)`, which skips only three characters, leaving any trailing `[ \t\r]*` in the body. The original code also left the trailing text in the body. This preserves prior behavior for the body. No defect is visible in the hunk.

Reviewer: haiku

### Run Digest

- Response length: 7787 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 37
- Tokens — prompt / cached / cache write / completion / reasoning: 1894761 / 1631256 / 263479 / 91375 / not computed
- Duration: 395.1 s
- Cost: $0.41
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
