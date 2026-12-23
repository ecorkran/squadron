---
docType: review
layer: project
reviewType: slice
slice: judge-pr-findings-before-posting
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261222
dateUpdated: 20261222
reviewedSha: 6ad22b476f4ff33e49146bbddf48626792f6a7bc
reviewedBlob: d4caa835e5f9c1e63d8a0fc97baad9178399e2f0
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 94
injected:
  - key: input
    path: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md"
    chars: 35808
    sha256: 28eedb0169cc800dfbc71ede58f15992228cf32b0a97f686ffc7f78ac1289285
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
    chars: 29858
    sha256: 1793e222a9f76051b1c2c3e4a06649cb72e8f7f79d4db8924a6af2e9af4b11e7
    whole: true
filesRead:
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/cli/commands/review_pr_post.py"
  - "src/squadron/review/postable_review.py"
  - "src/squadron/review/saved_pr_review.py"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "src/squadron/review/models.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/recipes/comb_call.py"
  - "src/squadron/recipes/decisions.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/core/file_write.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/cli/commands/review_recipe.py"
  - "src/squadron/codehost/worktree.py"
  - "src/squadron/config/keys.py"
  - "tests/codehost/test_import_boundaries.py"
  - "tests/cli/test_review_pr_persistence.py"
  - "tests/review/test_saved_pr_review.py"
  - "src/squadron/review/run_cost.py"
  - "src/squadron/codehost/models.py"
  - "src/squadron/data/models.toml"
  - "src/squadron/data/templates/comb.yaml"
  - "src/squadron/review/coverage.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/prs.json"
  - "project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "src/squadron/providers/openai/agent.py"
searches:
  - "grep def (call_comb|parse_decisions|stage_model|recall_findings|drop_findings|post_review|merged_verdict|judged_findings|run_review_with_profile|builtin_template|write_new_file|json_fields)\\b|class (ScratchWorktree|PostableReview|RunCost|DecisionParse|StructuredFinding|ReviewFinding|WorktreeError|PullReq\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep COVERAGE_CATEGORY|SCORED_SEVERITIES|pr_judge|judge_model|REVIEW_PR_|review\\.call_timeout_s|CALL_TIMEOUT in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep class (RecallFinding|CombDecision|CombVerdict)\\b|UNDECIDED|class StageConfig\\b in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/recall_run_models.py"
  - "grep def (_exit_on|_resolve_save_outcome|_run_review_command|save_review_result|archive\\w*|_archive\\w*)\\b|class CliPersist|class SaveOutcome|def run\\(self|convention_root in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep review_pr_judge|judge|pr_judge|_judge\\b in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep judge_model|benchmark\\.|CONFIG_KEYS|review\\.external_reviews_dir|review\\.call_timeout_s|review\\.pr_ in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep PostableReview\\(|drop_findings|CONFIG_KEYS|test_import_boundaries|recall_findings\\(|json_fields=|external_reviews_dir in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/**/test_import_boundaries.py in /Users/manta/source/repos/manta/squadron"
  - "grep PostableReview\\(|drop_findings\\(|CONFIG_KEYS|len\\(CONFIG|set\\(CONFIG|recall_findings\\(|json_fields|from_result\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep glob\\(|rglob\\(|iterdir\\(|-gate\\.|\\*-review\\.|\\{index\\}-review in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _REVIEW_FILE_GLOB\\s*=|REVIEWS_DIR_GLOB|_glob\\(|pr-\\{|\"pr-\"|f\"pr- in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep runner|def resolve_pull_request|def identify_operator|class CodeHost in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/protocol.py"
  - "grep sol-r|\\bsol\\b in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/data/templates/comb.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep def (require_known_model|model_allows_tools|resolve_model_alias|model_effort|model_max_output_tokens|get_all_aliases)\\b|class UnknownModelAliasError in /Users/manta/source/repos/manta/squadron/src/squadron/models/aliases.py"
  - "grep COVERAGE_CATEGORY|coverage_finding|\"coverage\"|section coverage|SECTION_COVERAGE in /Users/manta/source/repos/manta/squadron/src"
  - "grep class (RateLimitError|ProviderError|ProviderTimeoutError|EmptyDiffError)\\b|call_timeout_s|REVIEW_CALL_TIMEOUT_KEY in /Users/manta/source/repos/manta/squadron/src"
  - "list_files project-documents/user/slices/388*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/**/* in /Users/manta/source/repos/manta/squadron"
  - "grep RateLimitError\\b in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/out/*-lp-new-*.json in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/{judge_pr.py,convert.py,comb.py,judge_sdk_proxy.py,ANSWERS.yaml,RESULTS.md} in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/ANSWERS.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep 169|45 of|37 |sol-r|2026-12-1[45]|lp-new|haiku-line-pass in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "grep \"url\"|\"id\"|\"pr\"|\"number\" in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/prs.json"
  - "grep \"(pr|reviewed_sha|structured_findings|findings|description|complete|verdict|model)\"\\s*: in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/out/keycloak-ke37429-lp-new-1.json"
  - "grep \"(squadron|trading-data|trading-ui)\" in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/prs.json"
  - "grep \"(description|verdict|reviewed_sha|\\\"pr\\\")\" in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/out/keycloak-ke37429-lp-new-1.json"
  - "grep lp-new|haiku-line-pass|prs\\.json|judge_pr|convert\\.py|comb\\.py in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/run.sh"
  - "grep amoeba|cal\\.com|keycloak/keycloak/pull/37429 in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/prs.json"
  - "grep prs\\.json|glob|\\.json|kept|outside_change|structured_findings|def main|argparse|add_argument in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/convert.py"
  - "grep kept|outside_change|structured_findings|def |prs\\.json|glob|sandbox|changed_files|head_sha|add_argument in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/comb.py"
  - "grep \"name\"\\s*: in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/cases.json"
  - "grep amoeba in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep \"name\"\\s*:\\s*\"(squadron|trading|amoeba) in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/cases.json"
  - "grep 2026-12-15|sonnet-5-5|Sonnet 4\\.5|judge_sdk_proxy in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "grep judge (model|is|was)|Sonnet|sonnet|12-15|since in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "grep judge_model|claude-sonnet|sonnet in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/judge_sdk_proxy.py"
  - "grep _Posted|Posted \\{|hidden|unthreaded|def compose_summary|def counts_text|def review_body in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files {commands/sq/review.md,docs/COMMANDS.md,README.md,CHANGELOG.md,DEVLOG.md} in /Users/manta/source/repos/manta/squadron"
  - "grep RateLimitError in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep _Posted|Posted \\{|kept of|of \\{total|total_findings|hidden|not threaded|unthreaded in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep total_findings|_Posted|kept of|hidden|unthreaded|not threaded in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep 389|judge|Judge in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "list_files /Users/manta/.config/squadron/martian-20261122/** in /Users/manta"
  - "grep COMMANDS\\.md|README|commands/sq|review\\.md|sq/review|len\\(\\s*CONFIG_KEYS|set\\(CONFIG_KEYS|splitlines\\(\\)\\)\\s*[<>]|300 lines|line_count|MAX_LINES in /Users/manta/source/repos/manta/squadron/tests"
  - "grep to_dict\\(\\)\\.keys\\(\\)|set\\(payload\\)|sorted\\(payload|keys\\(\\)\\) ==|structured_findings\"\\]\\[0\\]\\.keys|== \\{\\s*\"verdict\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def test_|assert|--post|--from|--drop|options|opts|param in /Users/manta/source/repos/manta/squadron/tests/cli/test_command_surface.py"
  - "grep def test_|assert|REVIEW|--post|--from|--drop|--inline in /Users/manta/source/repos/manta/squadron/tests/cli/test_command_gate_text.py"
  - "grep --drop|--from|--inline|--from FILE|Do not re-run the review in /Users/manta/source/repos/manta/squadron"
  - "grep surface|file_flags|_file_long_options|review\\.md|SKILL|def _file in /Users/manta/source/repos/manta/squadron/tests/cli/test_command_surface.py"
  - "grep except (Exception|BaseException)|except \\w+Error as|raise ProviderError|raise ProviderRateLimitError in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep class (EmptyFinalTurnError|\\w+Error)\\((Exception|RuntimeError|ValueError|ProviderError|OSError)\\) in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep class EmptyFinalTurnError|class WorktreeError|class WorktreeCreationError|class ProcessTimedOutError in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ProcessTimedOutError|except WorktreeError|WorktreeCreationError\\( in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/worktree.py"
  - "grep raise ProcessTimedOutError|class ProcessTimedOutError in /Users/manta/source/repos/manta/squadron/src/squadron/core/process_runner.py"
  - "grep apply_section_coverage|section_coverage\\(|def apply_\\w*coverage|check_section_coverage in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep archive_existing_review|ARCHIVE_SUBDIR\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep -judge\\.|\\*-judge|judge\\.\\{|-judge\\{|\"-judge\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \\bprivate\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
sectionsInDocument: 39
sectionsCovered: 39
effort: xhigh
turns: 95
promptTokens: 8066919
cachedTokens: 7750458
cacheWriteTokens: 316373
completionTokens: 177585
durationSeconds: 732.7
costUsd: 1.03703
costBasis: provider
runId: run-20261223-p4-bb6ce1d2
squadronVersion: 0.26.0
findings:
  - id: F001
    severity: concern
    category: scope
    summary: "The `--drop` verdict change departs from the plan's \"behave exactly as 387\" criterion"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:242-249"
    conflictsWith: "project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - id: F002
    severity: concern
    category: correctness
    summary: "`merged_verdict` cannot take the findings `drop_findings` holds, and would give a silent PASS"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:246-247"
  - id: F003
    severity: concern
    category: test-breakage
    summary: "The saved JSON's `complete` key has no named writer, and the obvious writer breaks a pinned 387 test"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:245-246"
  - id: F004
    severity: concern
    category: data-loss
    summary: "An archived review's judge record is overwritten by the next judged review, so its dropped reasons are lost"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:340-342"
  - id: F005
    severity: concern
    category: error-handling
    summary: "A record that cannot be written lets the post go ahead, and the dropped reasons go unrecorded"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:303-306"
  - id: F006
    severity: concern
    category: error-handling
    summary: "Judge exceptions other than `JudgeError` escape, including a timed-out `git worktree add`"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:288-294"
  - id: F007
    severity: concern
    category: typing
    summary: "`call_comb` takes a list, but `recall_findings` returns a tuple"
    location: "src/squadron/recipes/comb_call.py:67"
  - id: F008
    severity: concern
    category: interface
    summary: "The judge API gives two entry points for 388 and does not say how the sync one runs"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:424-442"
  - id: F009
    severity: concern
    category: measurement
    summary: "The D10 measurement input is 60 files per run, not 50, and the design leaves the harness's convention root undefined"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:396-397"
  - id: F010
    severity: concern
    category: interface
    summary: "Recovery from a judge failure on a default (markdown) review has no path that avoids a re-review, and the slash-command rules forbid that"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:265-268"
  - id: F011
    severity: concern
    category: proportionality
    summary: "The design is heavier than the slice needs; these parts can be cut or trimmed"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:637-641"
  - id: F012
    severity: note
    category: documentation
    summary: "\"A dry run writes no file\" is wrong for a new review"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:352"
  - id: F013
    severity: note
    category: error-handling
    summary: "`check_judge_options` must map `StageConfigError` and unknown aliases to the refusal rows"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:273-282"
  - id: F014
    severity: note
    category: measurement
    summary: "The judged `kept` set is not comb.py's `kept`"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:401-403"
  - id: F015
    severity: note
    category: code-structure
    summary: "`review_pr` is already about 285 lines, and the judge wiring should go in a helper"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:678-679"
  - id: F016
    severity: note
    category: transparency
    summary: "A judged post shows only the count line, so a reader cannot see that a judge removed findings"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:251-252"
  - id: F017
    severity: note
    category: security
    summary: "PR-derived text reaches the judge unfenced, and a PR author can use that to hide a real finding"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:646-652"
  - id: F018
    severity: pass
    category: verification
    summary: "The existing symbols and measurements the design relies on check out"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:101-131"
---

# Review: slice — slice 389

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The `--drop` verdict change departs from the plan's "behave exactly as 387" criterion

D5 changes `drop_findings` for every `--drop` of an incomplete review, not only judged posts. Excluded (lines 76-77) admits it. The plan entry's success criterion (380-slices lines 326-327) says that without the option, `--post`, `--inline`, `--from` and `--drop` "behave exactly as 387 left them." Success criterion line 483 repeats the change. Fix: apply the complete-aware verdict only on the judged path (for example, compute the judged verdict in `apply_judgement`), and leave `--drop` as 387 shipped it. If the `--drop` fix is wanted, make it its own change.

### [CONCERN] `merged_verdict` cannot take the findings `drop_findings` holds, and would give a silent PASS

D5 says `drop_findings` "uses `merged_verdict`'s rule." `merged_verdict` takes `list[ReviewFinding]` and reads `finding.severity` as a `Severity` (`src/squadron/review/parsers.py:156-189`). `drop_findings` holds `StructuredFinding`s, whose `severity` is lower-case text (`src/squadron/review/models.py:80`, set by `.lower()` at `:578`). `Severity.FAIL in {"fail"}` is false, so a CONCERN or FAIL left in place yields PASS (or UNKNOWN when incomplete). The design should name the rule it means: `verdict_from_severities(f.level for f in kept)`, then, when `complete` is false, FAIL if that verdict is not PASS and UNKNOWN otherwise.

### [CONCERN] The saved JSON's `complete` key has no named writer, and the obvious writer breaks a pinned 387 test

D5 says a PR review's saved JSON "gains the same key," but no component in Component Structure writes it. `PrTarget.json_fields()` (`src/squadron/cli/commands/review_pr.py:183-189`) takes no result, so the value must come from `result.recipe` through `save_review_result`'s `json_fields` (`src/squadron/review/persistence.py:1094-1097`) or through `to_dict`. Adding it to `json_fields` fails `tests/cli/test_review_pr_persistence.py:216-228`, which asserts exact equality. Success criterion line 500-501 requires 387's tests to pass unchanged, so the design has to choose a writer that leaves that test intact and say which one.

### [CONCERN] An archived review's judge record is overwritten by the next judged review, so its dropped reasons are lost

Each save archives the prior review into `reviews/archive/` (`src/squadron/review/persistence.py:920-975`, called on every save at `:1119`). The record is never archived. Lines 340-342 keep the old record "until the new review is judged," and lines 348-351 overwrite it. Once the new review is judged, the old review survives in `archive/` with no record, so the reasons for what was dropped from it are gone. The plan requires "Every dropped finding can be read afterwards" (380-slices lines 322-323). Fix: call `archive_existing_review` on the record path before writing a new record.

### [CONCERN] A record that cannot be written lets the post go ahead, and the dropped reasons go unrecorded

The design says a record that cannot be written gets a WARNING and the post goes ahead, and that "the verdict lines on stderr (D8) are then the only account of what was dropped." The architecture's no-gate rule (380-arch lines 197-199) is about the artifact save, not the judge record. The plan requires that every dropped finding "can be read afterwards" (380-slices 322-323), and an unattended 388 run does not read stderr. Fix: write the record before the post, and when a judged run cannot write it (and `--no-save` is not set), refuse the post with exit 1 and no host write. State that exception explicitly for `--no-save`.

### [CONCERN] Judge exceptions other than `JudgeError` escape, including a timed-out `git worktree add`

The design maps provider errors and worktree failures to `JudgeError`, and 388 catches only `JudgeError` (lines 458-459, 519-520). `ScratchWorktree.__enter__` runs `git worktree add` with a timeout and converts only a non-zero exit and `MetadataLockError` (`src/squadron/codehost/worktree.py:297-304`). A hung add raises `ProcessTimedOutError` (`src/squadron/core/process_runner.py:161`), which is not a `WorktreeError`. So `run_judge`'s "a `WorktreeError` becomes `JudgeError`" (lines 451-452) misses the timeout, and the arch's "host call exceeded its timeout" becomes a traceback. The review path has the same gap at `review_pr.py:478`. Test case lines 630-631 imply that a non-provider error propagates, but no handling is defined. Fix: convert `ProcessTimedOutError` in `run_judge` (or in `ScratchWorktree`), and state what the command does with any other exception on the judge path.

### [CONCERN] `call_comb` takes a list, but `recall_findings` returns a tuple

The pseudo-code at design lines 148-149 passes `findings=recall_findings(sent)`. `recall_findings` returns `tuple[RecallFinding, ...]` (`src/squadron/recipes/recipe_outcome.py:212-214`). `call_comb` is typed `findings: list[RecallFinding]`, so the call fails the stated pyright criterion (line 509). Wrap the result in `list(...)`, or have the new form return a list.

### [CONCERN] The judge API gives two entry points for 388 and does not say how the sync one runs

The block headed "For 388" (lines 424-431) lists only `async def judge_review`. Integration requirements (lines 519-520) and the Provides list (lines 458-459) name `check_judge_options`, `run_judge` and `apply_judgement`. `run_judge` is declared not async and "runs `judge_review` to its end" (line 442), without saying how. The CLI pattern is `asyncio.run` (`src/squadron/cli/commands/review.py:937`). If 388's loop is asynchronous, a sync `run_judge` built on `asyncio.run` raises inside a running loop. The `run_judge` signature also omits the run id that `ScratchWorktree` needs (`src/squadron/codehost/worktree.py:248-256`; D4 says "its own run id," lines 209-213). State which entry 388 calls, its sync or async contract, and where the run id comes from. 388's design is not in the repository, so the consumer side is unverified.

### [CONCERN] The D10 measurement input is 60 files per run, not 50, and the design leaves the harness's convention root undefined

`out/*-lp-new-1.json` matches 60 files. These are the 50 public cases in `cases.json` (50 entries) plus the ten original cases, which are not in `cases.json`: amoeba-122, squadron-175/197/932, trading-data-188/225/227/307/921 and trading-ui-103. The same holds for `-2`. A loop over that glob would judge ten PRs with no golden set into a precision figure that gates 388. Name the 50 cases from `cases.json` as the input set. Two more gaps: the sampled stored review has no `complete` key, so `judge_pr.py` must set it when it builds the `PostableReview`; and D4's `checkout_cwd` is undefined for the harness, even though it decides which conventions file enters the judge's system prompt (`src/squadron/review/review_client.py:771-783`). Without it, the measured judge may not be the shipped one.

### [CONCERN] Recovery from a judge failure on a default (markdown) review has no path that avoids a re-review, and the slash-command rules forbid that

The default save is markdown, and `--from` reads only JSON (`src/squadron/review/saved_pr_review.py:94-102`). A judge outage on a default run therefore leaves nothing `--from` can post. The design's only path is "the command is run again" (line 268). But `commands/sq/review.md:281` says "Do not re-run the review to retry the post," and `tests/cli/test_command_gate_text.py:133-136` pins that text. The same file (`review.md:283`) lists the flags an agent passes only when the operator typed them (`--inline`, `--from`, `--drop`). `--judge` is not on that list, though it changes what is posted. Fix: have a judged run save JSON so that the retry is `--from --judge`, or name the markdown case as a re-review and change the slash-command text. In either case, add `--judge` to the "only when typed" line when the doc update (lines 67-68) is made.

### [CONCERN] The design is heavier than the slice needs; these parts can be cut or trimmed

- The Risk section restates RESULTS.md figures (lines 637-641). Cite the file instead.
- D6's prose on duplicate and unknown ids (lines 300-301) repeats Test Cases 611-612. Keep the test lines.
- D2's recipe paragraph (lines 191-194) and the rejected-alternative paragraphs (173-175, 201-202, 270-271) explain choices the implementer does not need. Trim each to a line.
- Record fields with no named reader: `profile` (line 329, derivable from `alias` through `models.toml`) and `schema_version` (line 324). Keep each only if a reader is named.
The D10 measurement columns should stay, because the plan asks for recall and precision and the design adds the drop and golden detail to decide 388's default.

### [NOTE] "A dry run writes no file" is wrong for a new review

On a new review the review is saved before posting, and `--dry-run` does not gate that save (`src/squadron/cli/commands/review_pr.py:493`). A `--post --judge --dry-run` run writes the review file, though no record. D8 (lines 372-375) is correct on this point. Change line 352 to "A dry run writes no record file."

### [NOTE] `check_judge_options` must map `StageConfigError` and unknown aliases to the refusal rows

`stage_model` raises `StageConfigError` for an unknown alias or one with no profile (`src/squadron/recipes/stage_config.py:96-108`). The shared check in `model_ref.py` covers only the tool-use and key-variable checks (`src/squadron/recipes/model_ref.py:136-171`). The design's first refusal table says "unknown or no profile → the alias," but does not say which function produces that message. Name the mapping in `check_judge_options`.

### [NOTE] The judged `kept` set is not comb.py's `kept`

`comb.py` writes `kept` as KEEP only (`project-documents/user/reference/review-recall-results/20261122-martian/comb.py:45`). D10 defines `kept` as KEEP, UNDECIDED and not-sent findings, which is what gets posted. The file shape matches, but the semantics do not, so the judged entries are not directly comparable with earlier comb entries in RESULTS.md. Say so in the RESULTS.md section.

### [NOTE] `review_pr` is already about 285 lines, and the judge wiring should go in a helper

`review_pr` spans `src/squadron/cli/commands/review_pr.py:224-509`, far past the ~50-line guideline. The design adds an option and several calls to it. Move the judge steps into one helper in `review_pr_judge.py`, so `review_pr` gains a single call.

### [NOTE] A judged post shows only the count line, so a reader cannot see that a judge removed findings

The architecture says a comment carries what was reviewed "and by what" (380-arch lines 191-194), and that comment and artifact are drawn from the same findings so they do not disagree (lines 197-199). A judged comment and its saved review now differ by design. The plan accepts the count line (380-slices 320-321), so this is a deliberate trade-off. Recording it in the architecture would make it explicit.

### [NOTE] PR-derived text reaches the judge unfenced, and a PR author can use that to hide a real finding

The design reads the fence rule as covering only PR title, body, issues and comments (380-arch lines 280-289). The judge is sent findings that quote PR code and comments, and it reads the PR's own files, so a PR author can write comments aimed at the judge and make a real finding DROP, with no sign on the PR. The existing combs already do this, and the risk is recorded. D10 does not measure the adversarial case, so the 388 default-on decision should not rest on D10 alone for outside contributors.

### [PASS] The existing symbols and measurements the design relies on check out

Confirmed in code and data: `call_comb`, `parse_decisions` with `DecisionParse.is_empty` and the UNDECIDED fill (`src/squadron/recipes/decisions.py:58-81`); `recall_findings`; the 953 refusal checks (`src/squadron/recipes/model_ref.py:136-171`); `stage_model`; `ScratchWorktree` as a context manager with `run_id` (`src/squadron/codehost/worktree.py:248-256`); `write_new_file(force=True)` (`src/squadron/core/file_write.py:41-57`); `RunCost.json_fields()`; the save after the worktree block (`review_pr.py:475-493`); `_exit_on` (`src/squadron/cli/commands/review.py:490`); `benchmark.judge_model` as a str key with default None (`src/squadron/config/keys.py:47`); the `_Posted` line (`src/squadron/review/pr_comment.py:69-70`); the coverage finding's category and prepend (`src/squadron/review/coverage.py:10, 103-112`); `sol-r` as the first verifier of the shipped recipe; the RESULTS.md 2026-12-14 figures (169 sent, 51 disputed, 45 removed); and the 2026-12-15 judge model change.

### Run Digest

- Response length: 30303 chars
- Response is newline-free: no
- Tool calls made: 94
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 95
- Tokens — prompt / cached / cache write / completion / reasoning: 8066919 / 7750458 / 316373 / 177585 / not computed
- Duration: 732.7 s
- Cost: $1.04 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 18
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 18
- Finding-shaped matches — surviving validation: 18

## Resolution

- F001: changed. The complete-aware verdict is applied in `apply_judgement` only; `drop_findings` keeps 387's rule, so `--drop` without `--judge` is as 387 left it. The `--drop` gap is deferred to issue #424.
- F002: changed. D5 names the rule: `verdict_from_severities(f.level for f in kept)`, then FAIL when not PASS, otherwise UNKNOWN, and says `merged_verdict` cannot be called. One Test Case added for a kept concern.
- F003: changed. D5 and Component Structure name the writer: the save step in `review_pr.py` adds `complete` to the keys it passes as `json_fields`; `PrTarget.json_fields()` is unchanged.
- F004: changed. D7 has `apply_judgement` call `archive_existing_review` on the record path before writing over a record. One Test Case added.
- F005: changed. When the review was saved, a record that cannot be archived or written raises `JudgeError` and nothing is posted. With no saved review (`--no-save`, or a failed save) there is no record and the post goes ahead with a WARNING.
- F006: changed. `run_judge` converts `ProcessTimedOutError` as well as `WorktreeError`; D6 says any other exception is not caught and ends the command with the review saved and nothing posted. One Test Case added.
- F007: changed. The Data Flow call passes `list(recall_findings(sent))`.
- F008: changed. API Contracts says 388 calls `check_judge_options`, `run_judge` and `apply_judgement`, not `judge_review`; `run_judge` is synchronous on `asyncio.run`, a caller with a running loop uses `asyncio.to_thread`, and it makes its own run id.
- F009: changed. D10 names the 50 cases in `cases.json` as the input and rules out the glob; `judge_pr.py` sets `complete` true; the sandbox is both the worktree and `convention_root`.
- F010: changed. D6 says a `--json` review is retried with `--from FILE --judge`, and a markdown review's retry is a new review a session starts only when the operator asks. `commands/sq/review.md` adds `--judge` to the only-when-typed flags and keeps its pinned sentence.
- F011: changed. Trimmed the Risk figures to a citation, D6's duplicate and unknown-id paragraph, D2's recipe paragraph and the rejected-alternative text in D1, D3 and D6; removed `schema_version` and `profile` from the record.
- F012: changed. D7 now reads "A dry run writes no record file."
- F013: rejected. A note; the refusal table already assigns the unknown-alias row to `check_judge_options`, and the mapping is an implementation detail.
- F014: rejected. A note asking for added text in RESULTS.md; D10 already defines `kept` for the judged entries.
- F015: rejected. A note; where the wiring sits in `review_pr.py` is for the task breakdown.
- F016: rejected. A note; the plan entry accepts the count line, and the architecture's 389 entry records the judged post.
- F017: rejected. A note; the risk is recorded, with the instruction to 388's design.
- F018: no change. A pass.
