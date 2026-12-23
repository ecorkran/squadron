---
docType: review
layer: project
reviewType: slice
slice: judge-pr-findings-before-posting
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261222
dateUpdated: 20261222
reviewedSha: 48b3e36bae605972580caea978fa4a6685de8faf
reviewedBlob: d4663fec64c2f70c8970fd404712c698f1bc7952
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 72
injected:
  - key: input
    path: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md"
    chars: 31073
    sha256: 9ffce9d520093bc93fdf2d9c35311f7906426592bdc2fe01d70f2258a453234d
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
    chars: 29858
    sha256: 1793e222a9f76051b1c2c3e4a06649cb72e8f7f79d4db8924a6af2e9af4b11e7
    whole: true
filesRead:
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "src/squadron/review/saved_pr_review.py"
  - "src/squadron/review/postable_review.py"
  - "src/squadron/review/pr_comment.py"
  - "src/squadron/review/models.py"
  - "src/squadron/review/coverage.py"
  - "src/squadron/recipes/comb_call.py"
  - "src/squadron/recipes/decisions.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/cli/commands/review_recipe.py"
  - "src/squadron/codehost/worktree.py"
  - "src/squadron/pr/inputs.py"
  - "src/squadron/cli/commands/review_pr_post.py"
  - "src/squadron/recipes/model_ref.py"
  - "tests/codehost/test_import_boundaries.py"
  - "tests/events/test_dispatcher.py"
  - "tests/cli/conftest.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/data/templates/comb.yaml"
  - "project-documents/user/reference/review-recall-results/20261122-martian/comb-truth.yaml"
  - "project-documents/user/reference/review-recall-results/20261122-martian/convert.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh"
  - "src/squadron/review/section_coverage.py"
searches:
  - "grep SCORED_SEVERITIES|COVERAGE_CATEGORY|def drop_findings|class PostableReview|def post_review|def recall_findings|def call_comb|def parse_decisions|def stage_model|def builtin_template|class ScratchWorktree|judge_model|REVIEW_PR_JUDGE|pr_judge|def json_fields|class RunCost in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/{review_pr,review_pr_from,pr_judge,recipe_outcome,model_ref,keys}*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files **/comb.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep findings\\._|_Posted|Posted \\{|Threads:|cost not reported in /Users/manta/source/repos/manta/squadron/src"
  - "grep def _exit_on|def _resolve_save_outcome|class CliPersist|def _run_review_command|def run_review_with_profile|convention_root|setting_sources_override|class SaveOutcome|def run\\(self in /Users/manta/source/repos/manta/squadron/src"
  - "grep def verdict_from_severities in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep PASS|UNKNOWN|stated in /Users/manta/source/repos/manta/squadron/tests/review"
  - "grep -judge\\.|-gate\\.|\"\\*-review\\.|\\*-review\\.\\*|glob\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep -judge[.\\-{]|_REVIEW_FILE_GLOB\\s*=|judge_results|JUDGE_FILE|judge\\.\\{|\\.json\"\\)?\\s*$ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep BENCHMARK_JUDGE_MODEL_KEY|REVIEW_EXTERNAL|external_reviews_dir|call_timeout_s|CONFIG_KEYS|max_unseen_diff_fraction|class ConfigKey|review\\.max_file_size_bytes\" in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep review_pr|review_pr_from|review_pr_post|saved_pr_review|pr_comment|recall_findings|verdict_from_severities|CONFIG_KEYS|benchmark\\.judge_model in /Users/manta/source/repos/manta/squadron/tests"
  - "grep COMMANDS\\.md|commands/sq|CHANGELOG|README|DEVLOG|len\\(CONFIG_KEYS\\)|sorted\\(CONFIG_KEYS|--from|--drop in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _check_judge_options|check_judge|pr_judge|judge_review|REVIEW_PR_JUDGE|review\\.pr_judge_model in /Users/manta/source/repos/manta"
  - "list_files {docs/COMMANDS.md,README.md,commands/sq/review.md,CHANGELOG.md,DEVLOG.md,docs/PR-MARKERS.md} in /Users/manta/source/repos/manta/squadron"
  - "grep could not read the code|has no provider profile|is unset or empty|CONFIG_KEYS|REVIEW_CALL_TIMEOUT|review\\.external in /Users/manta/source/repos/manta/squadron/tests"
  - "grep tool_use = false|has no provider profile|verifier '|needs ANTHROPIC|is unset or empty|_run_review_command|ScratchWorktree|persist|_exit_on|monkeypatch\\.setattr\\(.*review_pr in /Users/manta/source/repos/manta/squadron/tests"
  - "grep save|persist|exists\\(\\)|removed|rmtree in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_worktree.py"
  - "grep run_review_with_profile|review_call=|review_call: in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep -review\\.|f\"\\{.*\\}-review|\\.json\"|filename_stem|suffix in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep judge.*\\.json|judge\\.\\{|-judge|judge\\.md|write_text|_path\\( in /Users/manta/source/repos/manta/squadron/src/squadron/review/addressed"
  - "grep sol-r|haiku-line-pass|claude-sonnet-4\\.5|45 of 169|169|verified in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "grep sol-r|haiku-line-pass in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/user/reference/review-recall-results/{20261122-martian/*,ANSWERS.yaml,20261113-comb/*} in /Users/manta/source/repos/manta/squadron"
  - "grep 169|2026-12-14|opus-5-5|45 |37 |hits in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "grep 2026-12-14|169|opus-5-5|sol-r in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/RESULTS.md"
  - "grep 169|2026-12-14|12-14|removed|disputed|45 in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "grep kept|decisions|json\\.dump|def main|argparse|martian-20261122|review.*\\.json|glob in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep category=_?[A-Z_]*COVERAGE|_COVERAGE_CATEGORY|section_coverage\\(|TASK_GATE_CATEGORY\\s*=|category=\"[a-z-]+\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def json_fields|class FetchedRange|head_ref|changed_paths|head_sha|diff_range in /Users/manta/source/repos/manta/squadron/src/squadron/review/run_cost.py"
  - "grep class FetchedRange|    head_ref|    changed_paths|    head_sha|    diff_range|def resolve_model_alias|def get_positive_int_config in /Users/manta/source/repos/manta/squadron/src"
  - "grep def resolve_model_alias|def require_known_model|return \\(None, None\\)|raise UnknownModelAliasError in /Users/manta/source/repos/manta/squadron/src/squadron/models/aliases.py"
  - "grep \"unset\"|def config_unset|@config_app\\.command\\(\"unset|\\\"unset\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "list_files martian-20261122 in /Users/manta/.config/squadron"
  - "list_files * in /Users/manta/.config/squadron"
  - "grep \\.config|squadron|sandbox|mkdir|def main|argv in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/setup.py"
  - "grep post_saved_review|verifier '|tool_use = false|needs a diff|recall_findings\\(|check_from_options|REVIEW_RUN_OPTIONS in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files *haiku-line-pass*.json in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/out"
  - "grep _archive_prior|def _archive|ARCHIVE_SUBDIR in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep merged_verdict\\(|complete= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep comb-truth|comb\\.yaml|setting|project-documents|PROMPT|\\.yaml in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/comb.py"
  - "grep COMB_TEMPLATE|comb-truth|truth-only in /Users/manta/source/repos/manta/squadron/project-documents/user/reference"
  - "grep CODE_DIFF_REVIEW_MODEL in /Users/manta/source/repos/manta/squadron/src/squadron"
sectionsInDocument: 39
sectionsCovered: 39
effort: xhigh
turns: 73
promptTokens: 5740616
cachedTokens: 5454452
cacheWriteTokens: 286090
completionTokens: 148712
durationSeconds: 644.9
costUsd: 0.809533
costBasis: provider
runId: run-20261223-p4-bb6ce1d2
squadronVersion: 0.26.0
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "A judged post can show PASS for a review whose recipe stage did not complete"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:235-237"
  - id: F002
    severity: concern
    category: correctness
    summary: "A judged `--from` post exits 0 while its summary can say FAIL"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:293-295"
  - id: F003
    severity: concern
    category: state
    summary: "A re-review leaves the previous judge record beside the new review, describing findings that no longer exist"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:326-327"
  - id: F004
    severity: concern
    category: state
    summary: "A kill during the record write leaves truncated JSON, and a re-judge overwrites the last good record"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:300-301"
  - id: F005
    severity: concern
    category: integration
    summary: "Three of the functions 388 must call have no signatures"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:122-127"
  - id: F006
    severity: concern
    category: correctness
    summary: "The \"unknown ids only\" failure cannot be detected with the existing parser's empty check"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:283"
  - id: F007
    severity: concern
    category: missing-case
    summary: "The `--from` head-moved refusal has no test line or success criterion"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:218-222"
  - id: F008
    severity: concern
    category: measurement
    summary: "D10's judged entry cannot be built as written"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:366-370"
  - id: F009
    severity: concern
    category: security
    summary: "Text inside a PR can steer the judge into dropping a real finding from an unattended post, with no bound"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:581-587"
  - id: F010
    severity: concern
    category: arch-alignment
    summary: "The judged comment does not say that a second model decided what it shows"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:241-242"
  - id: F011
    severity: concern
    category: arch-alignment
    summary: "The judged post departs from \"gated exactly as today\" and from comment/artifact agreement"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:241-242"
    conflictsWith: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
  - id: F012
    severity: concern
    category: proportionality
    summary: "D10 re-runs work the slice does not need, and restates other sections"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:363-381"
  - id: F013
    severity: note
    category: principles
    summary: "Unjudged findings are kept by default"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:198-201"
  - id: F014
    severity: note
    category: schema
    summary: "A DROP line can carry no reason"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:315"
  - id: F015
    severity: note
    category: nfr
    summary: "Timeouts are named by reference, not restated with targets"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:282"
  - id: F016
    severity: note
    category: measurement
    summary: "The measured comb template and the shipped file differ in settings"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:179-180"
  - id: F017
    severity: note
    category: docs
    summary: "Frontmatter date is later than today"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:14"
  - id: F018
    severity: note
    category: test-cases
    summary: "One Test Case reads two ways"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:549-550"
  - id: F019
    severity: note
    category: tests
    summary: "`--judge` must stay out of the `--from` option list"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:169-170"
  - id: F020
    severity: note
    category: state
    summary: "A record-write failure leaves the drops only on stderr for an unattended run"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:288-291"
  - id: F021
    severity: pass
    category: dependencies
    summary: "Named dependencies exist with the shapes the design describes"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:88-95"
  - id: F022
    severity: pass
    category: process
    summary: "The walkthrough has no merge, push-to-target, or hand-off step"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:474-478"
---

# Review: slice — slice 389

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] A judged post can show PASS for a review whose recipe stage did not complete

After a drop, the verdict is `verdict_from_severities` over the kept findings (`src/squadron/review/saved_pr_review.py:155-160`). For recipe reviews the verdict is not derived from findings alone: `merged_verdict` returns "UNKNOWN or FAIL, never PASS" when the recipe is incomplete (`src/squadron/review/parsers.py:184-189`, called from `src/squadron/recipes/recipe_merge.py:255`). With no model configured, `sq review code`/`pr` defaults to the `haiku-line-pass` recipe (`src/squadron/cli/commands/review.py:733-735`). So an incomplete review with concerns is FAIL. The judge drops those concerns, the kept set is empty, the summary says PASS, and a new review exits 0 (D6, lines 293-295). A stated FAIL with no FAIL-level finding, and an UNKNOWN verdict, hit the same path. Fix: keep the reviewer's verdict wherever the findings do not derive it, or refuse `--judge` for such reviews, and carry the verdict's basis into `PostableReview`. Add a Test Case: an incomplete recipe review with every concern dropped gives verdict FAIL and exit 2.

### [CONCERN] A judged `--from` post exits 0 while its summary can say FAIL

D6 justifies the judged exit code with "so the command and the PR say the same thing", but applies it only to new reviews. `--from` keeps 387's rule that the verdict exit codes "do not apply: a post that went through exits 0" (`src/squadron/cli/commands/review_pr.py:320-322`). Walkthrough step 5 (lines 506-513) expects exit 0 for a judged post. The case the rationale rules out still happens on `--from`. Apply the judged exit code to `--from` too, or state why it differs.

### [CONCERN] A re-review leaves the previous judge record beside the new review, describing findings that no longer exist

A re-review of the same PR writes the same name. `save_review_result` archives only the prior review file to `archive/` (`src/squadron/review/persistence.py:937-975`). The record is not archived, removed, or stamped with a reviewed sha or digest (record shape, lines 306-317). After a push and re-review, `pr-42-judge.code.md.json` still holds decisions keyed to the archived review's ids, and nothing ties it to the review now at that name. Value's promise that what was dropped "can be read afterwards" (lines 52-53) then answers from the wrong review. The architecture requires archiving to apply unchanged (380-arch lines 188-189). Fix: archive the record with the review on save, or add `reviewed_sha` and the review file's SHA-256 to the record and have readers check both. Add a Test Case.

### [CONCERN] A kill during the record write leaves truncated JSON, and a re-judge overwrites the last good record

D7 writes the record before the post and says a re-judge "overwrites its record" (326-327). Nothing says the write is atomic. A process killed mid-write leaves partial JSON, and the good record has already been replaced. Name the handling: write a temp file in the same directory and `os.replace` it, and have a damaged record fail a read with a named error. Add a Test Case: an interrupted record write leaves the prior record intact.

### [CONCERN] Three of the functions 388 must call have no signatures

API Contracts gives `judge_review` and `apply_judgement` only. `check_judge_options(...)` and `run_judge(...)` are written as "(...)" (lines 123-124), yet 388 must call all three (lines 469-470). `run_judge` needs the PR record, the `FetchedRange`, a runner for `ScratchWorktree(runner, record, head_ref, run_id, checkout_cwd)` (`src/squadron/codehost/worktree.py:248-256`), the checkout path, and a review call that wraps `run_review_with_profile` with `convention_root` and `setting_sources_override=[]`. `call_comb` does not pass those two (`src/squadron/recipes/comb_call.py:75-85`), so the wrapper is part of the contract. Give the signatures in API Contracts.

### [CONCERN] The "unknown ids only" failure cannot be detected with the existing parser's empty check

The D6 table raises JudgeError for lines "for unknown ids only". `parse_decisions` returns an empty result only when no line matched at all (`src/squadron/recipes/decisions.py:77-78`). With unknown-id lines it fills every sent id as UNDECIDED (lines 79-81), so `DecisionParse.is_empty` (lines 52-55) is False. An implementation that checks `is_empty` would post the whole unjudged set. Specify the check as "every verdict is UNDECIDED", and add a Test Case: only `F9: KEEP` for three sent findings gives JudgeError with no host write.

### [CONCERN] The `--from` head-moved refusal has no test line or success criterion

A PR pushed after its review is ordinary use. D4 requires exit 1 naming both shas with no judge call. That row is not a JudgeError row, so the criterion at lines 437-439 does not cover it, and Test Cases (545-570) has no line for it. Add: `--from --judge` with fetched head ≠ `reviewed_sha` gives exit 1 naming both, zero judge calls, zero host writes.

### [CONCERN] D10's judged entry cannot be built as written

Three gaps:
- `comb.py` writes `kept` as KEEP only (`project-documents/user/reference/review-recall-results/20261122-martian/comb.py:45`), and `convert.py` keeps only indexes listed in `kept` (`convert.py:50-52`). D5 posts UNDECIDED findings and the coverage finding, which are not KEEP. A judged entry built this way measures a different post. State that `kept` = KEEP + UNDECIDED + every finding not sent.
- `run_review.sh` writes `to_dict()` JSON via `--output file` (`run_review.sh:37`). That JSON has no `pr` or `reviewed_sha`; those keys come only from a PR target (`src/squadron/cli/commands/review_pr.py:183-189`). `saved_pr_review.load` therefore rejects it (`saved_pr_review.py:57-62`). `judge_pr.py` needs a named conversion to `PostableReview`, with the reviewed sha taken from the sandbox head.
- The judged call also needs the D4 review-call wrapper. Say so.

### [CONCERN] Text inside a PR can steer the judge into dropping a real finding from an unattended post, with no bound

The judge reads the PR's own files with tools (lines 180-182), and findings quote them. The containment argument (lines 585-587) covers findings text, plus the fence rule for PR title, body, and comments, which the judge is not sent. A PR author can put a comment in their own code telling the judge to DROP a finding about it. The reviewer still raises the finding, the judge drops it, the PR shows nothing, and only the record has a reason. "It can do nothing else" holds for actions, not for what is posted. For 388, which posts unattended, either bound it (for example, a DROP must cite a file and line the judge read, and the parser checks the line exists in the worktree) or record it as a suppression path 388 must account for.

### [CONCERN] The judged comment does not say that a second model decided what it shows

The architecture requires the comment to say "by what" (380-arch lines 191-194) and the body to name the model (lines 298-299). D5 rejects a judge line because it changes 387's summary text for one case. The only model the post names is the reviewer, but the judge decides what appears. Add one line when a judge ran, naming the alias and the number dropped. That line appears only on judged posts, so the rejection's reason does not apply to unjudged posts.

### [CONCERN] The judged post departs from "gated exactly as today" and from comment/artifact agreement

The architecture says the review result is "displayed and gated exactly as today" (line 183), and that drawing the comment and the artifact from the same structured findings "keeps the comment and the artifact from disagreeing" (lines 195-199). The design posts a subset with a recomputed verdict and a judged exit code (D5, D6), while the saved review keeps the reviewer's verdict. That divergence is the slice's purpose, so bringing the design back in line means not building the judge. The PM needs to confirm whether the architecture's gating and agreement wording allows an opt-in, recorded, judged post before implementation.

### [CONCERN] D10 re-runs work the slice does not need, and restates other sections

The 50-PR run is the largest part of the slice: 50 new reviews, two scoring runs, a new harness script, and two doc sections. Cuts:
- Reuse the 50 `haiku-line-pass-1` outputs already in `20261122-martian/out/` as the shared input to both entries. Regenerate only if the judge's input shape changed, and state which. Both entries then share reviews, as D10 intends.
- D2's second bullet (lines 186-187) restates the template's three drop criteria. Point to `comb.yaml` instead.
- The comb-reuse claim appears in Overview (47-48), D2 (176-182), and Dependencies (92-93). Component Structure (99-130) and Data Flow (135-152) repeat the call sequence. Keep one copy of each.

### [NOTE] Unjudged findings are kept by default

D3 and D5 keep an UNDECIDED finding and post it. The general rules forbid silent fallback values. The count line and the record make this visible, so it is not silent, and D10 measures the undecided count. State the rationale: a per-finding fallback is kept, while a whole-judge failure is refused (D6).

### [NOTE] A DROP line can carry no reason

`parse_decisions` sets `reason` to None when the line has no reason text (`src/squadron/recipes/decisions.py:92`). D7's example shows a string, D8 prints "the reason", and walkthrough step 6 (line 519) requires every drop to have one. State the null case in D7.

### [NOTE] Timeouts are named by reference, not restated with targets

The architecture bounds every git call by the existing git timeout (380-arch lines 237-238) and makes a wedged call a named timeout error, not a hang (lines 141-145). The design inherits the scratch worktree and names `review.call_timeout_s` (line 282), without values. Restate the git timeout constant and the default call timeout that applies to the judge.

### [NOTE] The measured comb template and the shipped file differ in settings

The prompt text matches `20261122-martian/comb-truth.yaml`, but that file has `name: comb-truth` (line 1) and `setting_sources: [project]` (line 42). `src/squadron/data/templates/comb.yaml` has `name: comb` (line 7) and `setting_sources: []` (line 48), while its header says "copied unchanged" (line 2). `comb.py` defaults to the older `20261113-comb/comb.yaml` unless `COMB_TEMPLATE` is set (`comb.py:12`). RESULTS.md:163 says the shipped file was changed to truth-only wording after the measurement. D10's judged entry uses production's `[]`. Record which template and settings the 953 truth-only numbers used, so D2's "measured" claim is stated accurately.

### [NOTE] Frontmatter date is later than today

`dateUpdated: 20261223`; today is 2026-12-22.

### [NOTE] One Test Case reads two ways

"no review post" conflicts with "the summary lists the notes". Reword it as: no inline thread; the summary is posted with the notes.

### [NOTE] `--judge` must stay out of the `--from` option list

`tests/cli/test_review_pr_from.py:249-250` pins `REVIEW_RUN_OPTIONS` at 11 entries. `--judge` works with `--from`, so it must not join that tuple. Say so in D1 so an implementer does not add it.

### [NOTE] A record-write failure leaves the drops only on stderr for an unattended run

If the record cannot be written, the post goes ahead, and the drops survive only as stderr lines (D6). 388 runs unattended, and Value (lines 52-53) promises the drops "can be read afterwards". The choice is explicit; 388's design should know that stderr is then its only record.

### [PASS] Named dependencies exist with the shapes the design describes

Checked: `PostableReview` and `drop_findings` (`review/postable_review.py:16`, `review/saved_pr_review.py:139`); `post_review` (`cli/commands/review_pr_post.py:169`); `ScratchWorktree` (`codehost/worktree.py:234`); `call_comb`, `parse_decisions`, `stage_model`, `builtin_template`, `recall_findings`; `benchmark.judge_model` with default None (`config/keys.py:758-762`); `review.call_timeout_s`, `review.external_reviews_dir`; `RunCost.json_fields`; `FetchedRange` fields; `sol-r` and the verified recipe's verifiers. `CliPersist` saves at most once (`cli/commands/review_recipe.py:42-58`), so moving `persist.run` inside the worktree block (lines 154-158) is safe. The Risk figures (lines 576-580) match RESULTS.md:340-356.

### [PASS] The walkthrough has no merge, push-to-target, or hand-off step

The agent creates, posts to, closes, and deletes its own throwaway draft PR and branch, which the process permits. No step merges or pushes to `main` or the target branch.

### Run Digest

- Response length: 27927 chars
- Response is newline-free: no
- Tool calls made: 72
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 73
- Tokens — prompt / cached / cache write / completion / reasoning: 5740616 / 5454452 / 286090 / 148712 / not computed
- Duration: 644.9 s
- Cost: $0.81 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 22
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 22
- Finding-shaped matches — surviving validation: 22
