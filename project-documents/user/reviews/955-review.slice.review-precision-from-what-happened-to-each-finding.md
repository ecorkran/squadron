---
docType: review
layer: project
reviewType: slice
slice: review-precision-from-what-happened-to-each-finding
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: c46c24fbf23340661afcf6230d49184625ce5628
reviewedBlob: 8de7e2ba82c335bb8e37c851a1367ab7f6dd4abe
reviewedBlobCurrent: false
parentBlob: 7c5fc7376c433be28e027c1b39a95f0f987989f1
parentBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md"
    chars: 26553
    sha256: 46b72827f229d09bc40d0f3ec47e3d2892a47649c34b35aa93e699a1f1ec32be
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/review/addressed/models.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/review/addressed/screens.py"
  - "src/squadron/pipeline/head_stamp.py"
  - "src/squadron/data/pipelines/fix-reviewed.yaml"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/review/models.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/data/pipelines/P4.yaml"
  - "src/squadron/pipeline/loop_resolve.py"
  - "src/squadron/pipeline/state.py"
  - "tests/pipeline/actions/test_dispatch.py"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/models.py"
  - "src/squadron/pipeline/run_services.py"
  - "src/squadron/metrology/store.py"
  - "src/squadron/metrology/models.py"
  - "src/squadron/pipeline/actions/review_fold.py"
  - "src/squadron/data/pipelines/P6.yaml"
  - "tests/cli/test_install_commands.py"
  - "tests/pipeline/actions/test_review_action_single_file.py"
  - "tests/metrology/test_slice_range_models.py"
  - "src/squadron/review/addressed/verification.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/metrology/project_id.py"
  - "src/squadron/cli/commands/config.py"
  - "commands/sq/monitor.md"
  - "tests/docs/test_pr_doc_examples.py"
searches:
  - "grep FINDING_INPUT_FILE|def latest_review|def review_input_files|class ActionResult|def concern_plus|def read_findings|def compute_diff_since|class RoundDiff|def read_head|failed_command in /Users/manta/source/repos/manta/squadron"
  - "grep class MetrologyStore|def write_record|def load_record|def iter_records|RECORD_TYPE_|schema_version|record_type in /Users/manta/source/repos/manta/squadron"
  - "grep review-precision|\\(955\\)|\\(954\\)|\\(953\\)|^4[5-9]\\. |^5[0-9]\\. |disputed|baseline|Resolution in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep ^\\d+\\. \\[.\\] \\*\\*\\(|^\\d+\\. \\[.\\]|\\b95[3-5]\\b|review precision|precision|outcome in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep commit_each_iteration|def open_outcomes|class RecipeReviewInfo|finding_reviewers|reviewer_name|def merge_recipe|kept|recipe_sink in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^\\d+\\. \\[.\\] \\*\\*\\([^)]*\\)[^*]{0,90} in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep commit_each_iteration in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _findings_block|def _resolve_prompt_from_prior_review|feedback|Resolve CONCERN and FAIL|Finding \\{|\\[\\{.*severity|_FEEDBACK in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep class MetrologyRecord|model_config|extra=|def write_record|def load_record|def iter_records|class MetrologyStore|class RecordEnvelope|review_outcomes|recipe_review:|recipe_review: in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep class RecipeReviewInfo|finding_reviewers|reviewer_name|def merge_recipe|class RunServices|recipe_sink|class ActionContext in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _resolve_prompt_from_prior_review|_findings_block|Address the following findings|- \\[CONCERN\\]|- \\[FAIL\\]|- \\[NOTE\\] in /Users/manta/source/repos/manta/squadron"
  - "grep CONCERN_PLUS_SEVERITIES\\s*=|def project_id|project_id|class MetrologyStoreRecipeSink|raise .*project|no stable identity|Identity in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep typer.Typer\\(|add_typer|@.*\\.command\\(|def stats|\"stats\"|name=\\\"stats\\\"|outcome in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep _resolve_prompt_from_prior_review\\(|_findings_block\\(|REVISE_GUIDANCE|Address the following|Resolve CONCERN and FAIL in /Users/manta/source/repos/manta/squadron"
  - "grep class .*Error|raise |def derive_project_id|def resolve_project_id|def project_id in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/identity.py"
  - "grep def resolve_store_dir|class MetrologyStore\\b|def __init__|project_id|derive in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/store.py"
  - "grep feedback|dispatch: \\{ name: revise|- dispatch:|resolve in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep MetrologyIdentityError|except .*MetrologyIdentityError|class MetrologyIdentityError in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep resolve in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep from squadron\\.(review|metrology)\\b|import squadron\\.(review|metrology) in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep from squadron\\.metrology in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep metadata in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep class ActionResult|metadata:|findings:|outputs: in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/models.py"
  - "grep \\[:8\\]|\\[:\\s*8\\]|hash\\[|short_hash|recipe_hash in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall/real_work.py"
  - "grep \"metadata\"|\\.metadata\\b|def .*(to_dict|from_dict|_serialize|_deserialize|_result_from|_result_to)|ActionResult\\(\\s*$|ActionResult\\(\\*\\* in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep Step 4|Step 5|sq-monitor|outcome|acted on|dropped in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/{stats,cli/stats_outcome_views.py,cli/commands/stats.py,cli/commands/review*.py,docs/COMMANDS.md,docs/PIPELINES.md,CHANGELOG.md} in /Users/manta/source/repos/manta/squadron"
  - "grep ActionResult\\(|prior_outputs\\[|outputs=|def .*prior_output|def .*_result in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep def (load_|restore_|rebuild_|prior_outputs_from|_prior_outputs|resume_outputs)|ActionResult\\(success=|step_outputs_from|from_state in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files project-documents/**/sq-monitor/SKILL.md in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/stats/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files docs/{COMMANDS,PIPELINES}.md in /Users/manta/source/repos/manta/squadron"
  - "list_files **/sq-monitor/SKILL.md in /Users/manta/source/repos/manta/squadron"
  - "grep def location_path|def _location_path|UNVERIFIED_LOCATION\\s*=|def _check_path_existence|def _check_diff_membership in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep project_id in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep record_id|RecipeReviewInfo\\(|recipe= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep @stats_app\\.command|stats_app = |stats_app\\. in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/stats.py"
  - "list_files CHANGELOG* in /Users/manta/source/repos/manta/squadron"
  - "grep metadata|def fold_review_parts in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_fold.py"
  - "grep \"--max-cost\"|\"--param\"|\"-p\"|\"--max\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep max-cost|\"--param\"|\"--resume\"|def run\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep commit|CommitAction|\"commit\"|COMMIT in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/phase.py"
  - "grep from squadron\\.review\\b|import squadron\\.review\\b in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep class MetrologyStore|def write_record|def load_record|def iter_records|RECORD_TYPE_RECIPE_REVIEW|RECORD_TYPE_ in /Users/manta/source/repos/manta/squadron"
  - "grep def compute_diff_since|class RoundDiff|def read_head|def concern_plus|def read_findings|def latest_review|def review_input_files|FINDING_INPUT_FILE\\s*=|class ActionResult|class RecipeReviewInfo|def merge_recipe|def recipe_merge|def _findings_block|def review_action|class RunServices|class ActionCont\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep \\*\\*\\((48|955|953|954)\\)|\\(955\\)|955|review-precision|precision|disputed|Resolution in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep extra\\s*=|model_config|class MetrologyRecord|_SCHEMA_VERSION\\s*=|_SUPPORTED_SCHEMA_VERSIONS|schema_version:|recipe_review:|class SchemaVersionError in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep def _iter\\b|def _load\\b|record_type ==|record_type !=|def real_work|def build_real_work|real_work in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall"
  - "grep recipe_sink|metadata\\[|metadata=|input_file|FINDING_INPUT_FILE|review_file|review_files|REVIEW_FILE|reviewer_name|finding_reviewers|project_id|def _run|async def execute|class ReviewAction|max_revisions|--max|record_id in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep def merge_recipe|reviewer_name|kept|RecipeReviewInfo\\(|not_gating|findings=|dedupe|group in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_merge.py"
  - "grep \\[:8\\]|\\[:8\\]|hash\\[|recipe_hash|+ \" \\+ \"|def _recipe_key|key in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall/real_work.py"
  - "grep repeat_count|class ReviewerOutcome|-x\\{|f\"\\{alias\\}-x|-x2|REVIEWS_DIR\\s*=|FINDING_INPUT_FILE|def _fold|def fold|def _combine|finding_input_file|\\[FINDING_INPUT_FILE\\]|input_file\\\"\\] =|\\[\"input_file\"\\] in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class ReviewerOutcome|repeat: int|reviewer: str|source:|kept:|not_gating|disputed:|class RecipeOutcome in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_outcome.py"
  - "list_files {commands/sq/monitor.md,commands/agents/sq-monitor/SKILL.md,docs/PIPELINES.md,docs/COMMANDS.md,CHANGELOG.md,src/squadron/cli/commands/stats.py,src/squadron/cli/commands/review.py,src/squadron/cli/commands/review_outcome.py,src/squadron/cli/stats_outcome_views.py,src/squadron/stats/outcome_report.py,\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep ^#{2,3} |^\\s*\\d+\\.\\s+\\*\\*|Step 4|Step 5|acted on|dropped in /Users/manta/source/repos/manta/squadron/commands/sq/monitor.md"
  - "grep review|outcome|stats|add_typer|Typer\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/app.py"
  - "grep resolve|feedback|commit|revise|loop|review:|dispatch:|template:|until|branch in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/P4.yaml"
  - "grep def archive_existing_review|def save_review_result|def archive_existing|class StepTarget|def path|def review_path|archive|_archive|reviews_dir|name_suffix in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep resolve|Resolution|Resolve CONCERN|REVISE_GUIDANCE|RESOLVE in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep commit in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/phase.py"
  - "grep resolve in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep feedback|RESOLVE_STEP_NAME\\s*=|RESOLVE_KEY\\s*=|prompt|def |Resolution in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loop_resolve.py"
  - "grep $ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep ^\\s*(async def|def) |awaits_human|PAUSED|question|feedback|_resolve_feedback_prompt|_resolve_prompt\\(|resume in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep metadata|findings|def _result_to_dict|def _result_from|def serialize|def to_dict|prior_outputs|asdict in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep prior_outputs|ActionResult\\(|step_outputs\\[|_persist|checkpoint_state|save_state|on_step_complete|completed_steps in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def restored_action_results|ActionResult\\(\\*\\*|ActionResult\\(|metadata in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep class StepTarget|def name|def path|def filename|step_name|step_index|def _path|return .*Path|f\"\\{.*\\}-review in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep project_id|metrology\\.|def resolve_project_id|class ProjectIdentityError|raise in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/project_id.py"
  - "grep @\\w+_app\\.command|@stats_app|add_typer|typer\\.Typer|def \\w+\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/stats.py"
  - "grep class RealWorkRow|: (int|float|str|Decimal|float \\| None|int \\| None)|def build_real_work|def real_work_rows|def _row|cost|findings|Findings in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall/real_work.py"
  - "grep Address the following findings|- \\[CONCERN\\] |- \\[FAIL\\] |_findings_block|REVISE_GUIDANCE|Resolve each finding|feedback.*review in /Users/manta/source/repos/manta/squadron/tests"
  - "grep RunServices\\(|RecipeReviewInfo\\(|ActionContext\\( in /Users/manta/source/repos/manta/squadron"
  - "grep COMMANDS\\.md|PIPELINES\\.md|monitor\\.md|sq-monitor|vars\\(|dir\\(metrology|__all__|RECORD_TYPE_\\w+ for|for name in dir in /Users/manta/source/repos/manta/squadron/tests"
  - "grep RunServices\\(|findings ==|\\.findings == \\[|== RecipeReviewInfo|RecipeReviewInfo\\( in /Users/manta/source/repos/manta/squadron"
  - "grep RECORD_TYPE_|_FIXTURES|every record type|record type.*covered|mapping\\[|for record_type|_FIXTURE|_RECORDS in /Users/manta/source/repos/manta/squadron/tests/metrology/test_slice_range_models.py"
  - "grep UNVERIFIED|\"unverified\"|'unverified'|\"global\"|\"-\" in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep max-cost|project_id|set_key|def set\\b|@config_app\\.command|\\\"--max\\\"|real-work|real_work in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep ## Resolution in /Users/manta/source/repos/manta/squadron/project-documents/user/reviews"
  - "grep max.cost|\\\"--max\\\"|max_revisions|--param|project-level|project_level|\\.squadron\\.toml|--project in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep metrology|project_id in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep record_id|recipe_sink|sink_of|\\.write\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep def run_recipe_part|recipe_sink|sink_of\\(|record_id in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep iter_records\\(\\) in /Users/manta/source/repos/manta/squadron/src"
  - "grep RECIPE_METADATA_KEY\\s*=|RECORD_NOT_WRITTEN\\s*=|\\[:8\\] in /Users/manta/source/repos/manta/squadron/src"
  - "list_files project-documents/user/architecture/*.md in ."
  - "grep real-work|real work|recipe_review|recipe review|review precision|outcome in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "grep real-work|real work|recipe_review|recipe review in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-arch.model-benchmark.md"
  - "grep recipe: RecipeReviewInfo|structured_findings:|def to_dict in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep execute_stamped|read_head\\(|to_thread\\(read_head|record_first_head in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
turns: 155
promptTokens: 12268201
cachedTokens: 11691749
cacheWriteTokens: 576312
completionTokens: 322933
durationSeconds: 1453.9
costUsd: 1.711293
runId: run-20261214-p4-bca71560
squadronVersion: 0.25.13
findings:
  - id: F001
    severity: concern
    category: scope
    summary: "A maintenance slice adds a new feature area the architecture excludes"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:37"
    conflictsWith: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
  - id: F002
    severity: concern
    category: state-sequence
    summary: "A dispatch resumed after a pause re-reads HEAD, so its base can sit past the agent's commits"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:104"
  - id: F003
    severity: concern
    category: error-handling
    summary: "The store-failure path names no exception types"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:90"
  - id: F004
    severity: concern
    category: existing-code
    summary: "The named reviewer helper gives repeated reviewers a run-suffixed name"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:192"
  - id: F005
    severity: concern
    category: integration
    summary: "`recipe_review_id` has no defined source"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:127"
  - id: F006
    severity: concern
    category: spec
    summary: "The report's outcome columns cannot sum to Findings as defined"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:202"
  - id: F007
    severity: concern
    category: proportionality
    summary: "Overweight for a maintenance slice; the cuts are named below"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:199"
  - id: F008
    severity: concern
    category: correctness
    summary: "The fixed check measures the whole dirty tree, not the round"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:173"
  - id: F009
    severity: concern
    category: dependency-direction
    summary: "`review/` would import `metrology/`, reversing the existing direction"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:85"
  - id: F010
    severity: concern
    category: integration
    summary: "The outcome instruction reaches a dispatch path that records nothing, and tests pin the prompt"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:93"
  - id: F011
    severity: concern
    category: integration
    summary: "/sq:monitor cannot record after-run outcomes as written"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:187"
  - id: F012
    severity: concern
    category: duplicate-logic
    summary: "Cited-file derivation duplicates `location_path`"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:89"
  - id: F013
    severity: concern
    category: walkthrough
    summary: "The verification walkthrough cannot run as written"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:288"
  - id: F014
    severity: concern
    category: verification
    summary: "Verification walkthrough cannot pass as written: show and set address one record per file, and loop rounds share that file"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:296-312"
  - id: F015
    severity: concern
    category: contract
    summary: "Finding numbers cannot be recovered from `concern_plus(read_findings(...))`"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:148"
  - id: F016
    severity: concern
    category: parsing
    summary: "Answer grammar guesses outcomes from prefixes, and prose sets `unknown`"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:154-158"
  - id: F017
    severity: concern
    category: contract
    summary: "NOTE-only reviews contradict each other and still reach a reviser"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:158"
  - id: F018
    severity: concern
    category: duplication
    summary: "The cited-file check duplicates slice 305's `_diff_touches`"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:89"
  - id: F019
    severity: concern
    category: integration
    summary: "Findings with no location arrive as `unverified`, not absent"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:171-173"
  - id: F020
    severity: concern
    category: async
    summary: "Store and git calls in the async dispatch are not specified to run off the loop"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:93"
  - id: F021
    severity: concern
    category: state
    summary: "A reviser's answer can overwrite a person's or the monitor's `after_run` outcome"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:106"
  - id: F022
    severity: concern
    category: specification
    summary: "The monitor's dispositions have no mapping to the four outcomes"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:187"
  - id: F023
    severity: concern
    category: tests
    summary: "Two existing test pins break, and the design does not list them"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:148-150"
  - id: F024
    severity: concern
    category: consistency
    summary: "D4 says the plan calls an unsupported `fixed` \"disputed\"; the plan says the opposite"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:175"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F025
    severity: concern
    category: architecture
    summary: "The numbering contract is split across `dispatch.py` and `answers.py`, and `dispatch.py` is 1,405 lines"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:93"
  - id: F026
    severity: note
    category: dependencies
    summary: "Prerequisites omit slices the design depends on"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:69"
  - id: F027
    severity: note
    category: error-handling
    summary: "Corrupt records and concurrent writes are not addressed"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:183"
  - id: F028
    severity: note
    category: test-coverage
    summary: "Edge cases missing from Test Cases"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:325"
  - id: F029
    severity: note
    category: hidden-dependency
    summary: "Numbering couples the prompt and the record through an index"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:148"
  - id: F030
    severity: note
    category: convention
    summary: "A reviewer alias, a user-editable label, is used as a grouping key"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:199"
  - id: F031
    severity: note
    category: structure
    summary: "Size guide and key placement"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:91"
  - id: F032
    severity: note
    category: operator-experience
    summary: "Existing installs log a WARNING on every review with findings when no identity exists"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:129"
  - id: F033
    severity: pass
    category: state-sequence
    summary: "Run state keeps review metadata across a pause"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:114"
  - id: F034
    severity: pass
    category: existing-code
    summary: "Named interfaces exist with the stated shapes"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:73"
  - id: F035
    severity: note
    category: existing-code
    summary: "D1's rationale: the count is stale, and the archive is not mentioned"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:123"
  - id: F036
    severity: note
    category: reporting
    summary: "The report heading attributes outcomes to \"a person's own answer\"; the monitor records them too"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:204"
  - id: F037
    severity: note
    category: semantics
    summary: "A deferral to an issue counts as `fixed`"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:138"
  - id: F038
    severity: note
    category: semantics
    summary: "Uncommitted work before a revise reads as `touched`"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:173"
  - id: F039
    severity: note
    category: testing
    summary: "Test-case gaps outside normal use"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:330-346"
  - id: F040
    severity: note
    category: operator
    summary: "Walkthrough step 1 says to set `metrology.project_id` without giving the command"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:295"
  - id: F041
    severity: note
    category: sequencing
    summary: "The development approach writes parser tests before the real-reply fixture exists"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:352-356"
  - id: F042
    severity: note
    category: proportionality
    summary: "The resolve step writes two per-finding ledgers"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:162"
  - id: F043
    severity: note
    category: duplication
    summary: "The real-work label already exists and should be reused"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:201"
  - id: F044
    severity: pass
    category: compatibility
    summary: "Older builds ignore outcome records"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:129"
  - id: F045
    severity: pass
    category: storage
    summary: "The in-place rewrite is atomic"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:106"
  - id: F046
    severity: pass
    category: architecture
    summary: "The diff helper's layering follows the established direction"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:74-75"
---

# Review: slice — slice 955

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 22 findings | $0.6978 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 31 findings | $1.0090 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 32 → 25 findings | $0.0045 |

## Findings

### [CONCERN] A maintenance slice adds a new feature area the architecture excludes

The architecture's "does not belong here" list names "New feature areas (use the appropriate feature initiative)" (900-arch line 33). This slice adds a metrology record type and store (D1), two CLI command groups (`sq review outcome`, `sq stats outcomes`), a prompt contract, and an attribution rule. That is a measurement capability. The plan has already made this call once: entry 10 (900-slices lines 157–161) moved slice 305 under initiative 300 because it was "a new capability, which 900's scope excludes." The design records that the PM placed it here (line 37) but no scope exception. Either move it to initiative 300 as 305 was, or amend 900's scope before design proceeds.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Placement conflicts with the maintenance architecture's scope exclusion" (project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:37)

The maintenance architecture excludes "New feature areas (use the appropriate feature initiative)" (line 33). This slice adds a metrology record type, a store protocol, a `sq review outcome` command group, a `sq stats outcomes` report and a reviser prompt contract. It sits beside the model-benchmark initiative's recipe-review records and real-work report: `project-documents/user/architecture/420-arch.model-benchmark.md:44` says 430's report reads them. Line 37 gives only the plan's placement and does not argue why this is maintenance rather than the benchmark initiative. The project manager made that placement, so this is a flag for them, not a block. Fix: state the case against line 33, or name the initiative that would own it.

### [CONCERN] A dispatch resumed after a pause re-reads HEAD, so its base can sit past the agent's commits

Step 3 reads HEAD "before the agent runs." A dispatch that pauses with a question runs again on resume (line 337 tests exactly that), so HEAD is read again then. A dispatch agent commits its own work (src/squadron/pipeline/head_stamp.py:3–4). If it committed before asking, those commits fall before the new base, `compute_diff_since` misses them, and the answer reads `untouched` with no warning.

Fix: persist the pre-agent base in run state when the dispatch pauses, and use it on resume. Or state that a resumed dispatch's `fixed` answers are `not_checked`.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A killed or resumed step leaves orphan records and the wrong diff base" (project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:102-104)

Two sequences are unhandled.

(a) The review action writes its record before the step's result is saved. Run state restores only saved results (`src/squadron/pipeline/state.py:812-827`). A kill, or any stop before the step's result is saved, leaves a record that no run state names. The resumed run runs that step again and writes a second record. Record ids are random (`rout-<timestamp>-<8 hex>`, line 233), so nothing replaces the first. `sq stats outcomes` counts both, and the orphan stays `unanswered` with no recovery named.

(b) A resumed dispatch takes its base HEAD at resume (line 104). Commits the paused attempt made before its question fall before the new base, so their files read `untouched`.

Fix: key the record by (run id, step, iteration, part) and replace it on re-run, or have the report keep the newest per key. Store the base of the first attempt in the record or the step's params, so a resumed dispatch measures from it.

### [CONCERN] The store-failure path names no exception types

Line 90 says the open and record functions "log a WARNING and return when the store fails." Lines 129 and 211 say the same in other words. The types exist: `MetrologyIdentityError` (src/squadron/metrology/errors.py:16, raised by `derive_project_id` at identity.py:155) and `MetrologyStoreError` (errors.py:35). A store that cannot be written can also raise `OSError` from the write. Catching a named exception with a justifying comment is allowed. "Fails" is not an exception type. Slice 913 (plan entry 11) adopted ruff's BLE rule, so the natural `except Exception` fails `ruff check`, which is a Technical Requirement (line 277). List the exception types for each path.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Failure handling names no exception types, and says recording never fails a step" (project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:90)

Lines 90 and 129 say the store and identity failures "log a WARNING". Line 211 says "recording never fails a step." No exception types are named. The project rule for `try/except` requires either a re-raise after an ERROR log, or a handled named exception with a justifying comment (general rules, Exception Handling), and the BLE lint rule from slice 913 rejects broad catches. Read as written, an implementer catches `Exception`, which also hides a bug in the fold or the parser as "no record." Fix: name the caught types, such as `MetrologyStoreError` (`src/squadron/metrology/errors.py:35`), `OSError` for the file writes, and the project-identity error. Let everything else propagate, and reword line 211 to match.

### [CONCERN] The named reviewer helper gives repeated reviewers a run-suffixed name

D6 says "a repeated reviewer's runs give one alias," and test line 344 expects `haiku-xhigh`. The Interfaces list (line 77) names `reviewer_name`. But `recipe_merge.py:77–81` returns `f"{reviewer.reviewer}, run {reviewer.repeat}"` when `repeat_count > 1`. Using it would label rows `haiku-xhigh, run 2`. Repeated reviewers are normal use: P4's default first-review model is `haiku-xhigh-x2` (src/squadron/data/pipelines/P4.yaml:11), and the design's own test uses that name.

Fix: use `reviewer.reviewer`, the alias, and say so.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`reviewer_name` returns "alias, run N", not the alias the design expects" (project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:77)

Line 77 names `reviewer_name` as a source of reviewer aliases, and test line 344 expects `haiku-xhigh` for a repeated reviewer. `reviewer_name` returns `"{reviewer}, run {repeat}"` when `repeat_count > 1` (`src/squadron/recipes/recipe_merge.py:77-81`), which is the text the review file shows. The bare alias is `ReviewerOutcome.reviewer` (`src/squadron/recipes/recipe_outcome.py:118-121`). D6's line 192, "a repeated reviewer's runs give one alias," is satisfied only by `reviewer`. Line 194 also does not say how the joined name `haiku + haiku-xhigh` is ordered, and test line 343 depends on that order. Fix: name `ReviewerOutcome.reviewer` as the source, and state the join order.

### [CONCERN] `recipe_review_id` has no defined source

Line 127 says the record holds the `recipe_review` record id, and line 240 sets `recipe_review_id` for recipe reviews. No type the design lists carries it. `RecipeReviewInfo` (src/squadron/review/models.py:192–205) has no record id. The id is on the part's ActionResult as `metadata[RECIPE_METADATA_KEY]["record_id"]` (src/squadron/pipeline/actions/review_recipe.py:196–200), where it is `RECORD_NOT_WRITTEN` if the write failed. A split review keeps only the first part's metadata (src/squadron/pipeline/actions/review_fold.py:90–96), so a multi-part recipe review would carry one id for several records. The join promised in Provides (line 252) depends on this.

Fix: name the source, map the sentinel to `None`, and say which part's id is kept.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The recipe record id and recipe hash have no stated source" (project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:240)

The record needs `recipe_review_id` and `recipe_hash` for recipe reviews (lines 127, 240). The review action already holds the id: `run_recipe_part` writes `metadata["recipe"] = {"name", "complete", "record_id"}` (`src/squadron/pipeline/actions/review_recipe.py:196-200`; the key is `RECIPE_METADATA_KEY`, line 39). When the write fails, that id is the placeholder string `RECORD_NOT_WRITTEN` = "recipe record: not written" (`src/squadron/recipes/recipe_review.py:52`). The design would store that string as an id unless it maps to `None`. The hash is not in the review result. It comes from `recipe_hash(recipe)` (`src/squadron/recipes/recipe_record.py:105`), and the design names neither source. Line 94 adds `finding_reviewers` to `RecipeReviewInfo` (`src/squadron/review/models.py:191-205`), which has no record-id field. Fix: name `metadata["recipe"]["record_id"]` as the source, map the sentinel to `None` explicitly, and name where the hash comes from.

### [CONCERN] The report's outcome columns cannot sum to Findings as defined

Line 202 lists both "Fixed" and "Fixed (cited file untouched)" among seven columns. Line 203 says the seven are "disjoint and sum to Findings." The untouched column is a subset of Fixed, so the sum double-counts unless "Fixed" excludes it. The design never says so, yet Success Criteria (line 270) and walkthrough step 4 (line 312) test the sum. Define "Fixed" as the fixed answers that are not counted as untouched.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Report columns "Fixed" and "Fixed (cited file untouched)" are not defined as disjoint" (project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:202-203)

Line 203 says the seven outcome columns are disjoint and sum to Findings. Line 202 lists "Fixed" and "Fixed (cited file untouched)" as separate columns, but nothing says "Fixed" excludes the untouched ones. Read literally, an untouched fix counts twice, and acceptance line 270 ("its outcome columns sum to its findings") fails. Fix: "Fixed" counts `touched` and `not_checked`; the other column counts `untouched`.

### [CONCERN] Overweight for a maintenance slice; the cuts are named below

The architecture asks for "lighter-weight" process (900 Guidelines). This design has seven decisions, seven new or changed modules, a new store, two CLI groups, a 12-column report and 40 test lines. Cut or defer:

- `--json` on `sq stats outcomes` (lines 199 and 220). No consumer is named. Keep `--json` on `show`, which the monitor needs.
- The "Answered after run" column (line 202). It can be read from `show` or stated in the heading.
- Joined rows for dedupe groups (D6, line 194). Attributing a group to its first alias is the lighter rule.
- Prose that repeats Test Cases: line 158 (WARNING, test line 323), lines 171 and 173 (fix-check cases at lines 325–331), and line 211 (test line 336).
- Patterns (lines 210–211) and the ruff/pyright requirement (line 277) restate project rules.
- Data Flow (lines 102–110) repeats Component Structure and the walkthrough.

Keep `show` itself: `set` needs its numbers.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Proportionality: the surface is larger than Effort 3/5 and the maintenance guideline allow" (project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:83-98)

The component table lists 8 new modules and 12 changed files, plus docs and two monitor files, about 23 files in all. The maintenance architecture asks for "lighter-weight" process (`900-arch…md:41`). Cuts the slice can take:

- `sq review outcome show --json` (line 182). No consumer is named, and the walkthrough uses plain `show`.
- `stats/outcome_report.py` and `cli/stats_outcome_views.py` (line 97). Two modules for one three-table render. Fold them into one.
- The `OutcomeStore` protocol and `MetrologyOutcomeStore` (line 87). The wrapper adds little over `write_record`, `load_record` and `iter_records` (`src/squadron/metrology/store.py:451`, `:659`, `:495`). Keep the injection point, which the executor already uses for `recipe_sink` (`src/squadron/pipeline/executor.py:684`), and put the lookups in the models module.
- Restated content. The Included list (lines 47–55) repeats the component table (85–98) and the data flow (102–110). The Overview and Value restate the plan entry. Keep one of each.

Keep D6 and D7; plan entry 48 asks for both.

### [CONCERN] The fixed check measures the whole dirty tree, not the round

`compute_diff_since` (src/squadron/review/addressed/screens.py:86–123) unions `git diff <base>`, which runs from base to the working tree, with `git status --porcelain`. Any path already modified or untracked when the dispatch starts is in `changed_paths`, whether or not the agent touched it. Line 173 says the diff holds "the agent's own commits and its uncommitted edits" and leaves out edits made before the dispatch.

Most shipped loops start clean. `commit_each_iteration` appends a commit after each iteration's inner steps (src/squadron/pipeline/executor.py:2265–2270), and a design phase commits before its loop (src/squadron/pipeline/steps/phase.py:88). But `sq review <kind> --max` composes `[review, loop]` (src/squadron/pipeline/review_revise.py:33–75), so round 1's revise runs before any loop commit. The same happens after a failed round commit (executor.py:2276). In those runs a `fixed` answer on an uncommitted cited file always reads `touched`. The "cited file untouched" column, which D4 exists to show, then under-reports, and the heading at line 204 does not say so.

Fix: snapshot each path's state (or content hash) when the dispatch starts, and count a path only if its state changed. For a cited file that was already dirty, record `not_checked`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `review/` would import `metrology/`, reversing the existing direction

`AuthorOutcome`, `OutcomeSource`, `FixCheck` and `ANSWERABLE_OUTCOMES` go in `metrology/review_outcome_models.py` (line 85). The pure modules `review/outcomes/answers.py` and `fix_check.py` (lines 88–89) then use them. No module under `src/squadron/review/` imports `squadron.metrology`. Twenty-two metrology modules import `squadron.review`. `review/models.py:196` states the same rule for recipes: "`review/` writes it but never imports `recipes/`." As written, the review parser depends on the storage layer.

Fix: define the vocabulary in `review/outcomes/`, and have metrology import it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The outcome instruction reaches a dispatch path that records nothing, and tests pin the prompt

`_findings_block` has two callers: `_resolve_feedback_prompt` (src/squadron/pipeline/actions/dispatch.py:1066) and `_resolve_prompt_from_prior_review` (dispatch.py:1042). The second runs for any dispatch with no `feedback:` key that follows a review (dispatch.py:966). Line 93 says `_findings_block` appends the outcome instruction and only a `feedback` dispatch calls `record_answers`. So on the implicit path the reviser is asked for answer lines that nothing parses, and outcomes stay `unanswered` with no WARNING. All shipped revise steps set `feedback: review`, so the exposure is custom pipelines, but the path is supported (tests/pipeline/test_executor_loop_body.py:552 exercises it).

Also, `tests/pipeline/actions/test_dispatch.py:693–707` asserts the exact feedback prompt under a test named "unchanged," and lines 709–716 assert the implicit suffix. Lines 888 and 901 call `_findings_block` directly. The design names none of these as changing.

Fix: scope the numbering and instruction to the feedback builder, and list the tests that change.

Reviewer: haiku-xhigh, run 1

### [CONCERN] /sq:monitor cannot record after-run outcomes as written

D5 says Steps 4 and 5 "gain one instruction: record that decision with `sq review outcome set`." Two problems:

- `set` takes the finding's number. Numbers are positions in the review result's findings (line 148) and are not written into the review file. The monitor must run `sq review outcome show` first to learn them, and the instruction does not say so.
- The monitor evaluates every finding, including NOTE and PASS findings. The record holds only CONCERN and FAIL findings (line 245), and `set` exits 1 for a number not in the record (line 340). The monitor's drop instruction (commands/sq/monitor.md:76) and Step 5 (line 78) would hit that error for NOTE findings.

Fix: say to run `show --json`, match findings by id or title, record only CONCERN and FAIL findings, and state what happens to the rest. The same applies to commands/agents/sq-monitor/SKILL.md.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Cited-file derivation duplicates `location_path`

`cited_file` is described as its own derivation (line 89, and again at line 173). `src/squadron/review/parsers.py:266–278` already exports `location_path`, which returns the path before the first `:` or `#` and `None` for the unverified sentinel. Its docstring says consumers outside the module need the same answer and that "a second implementation would drift." The new code should call it and add only the missing normalisation, such as the `./` prefix. Interfaces Required (lines 73–77) should list it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The verification walkthrough cannot run as written

The preamble (line 288) says to run "from the slice branch's checkout." Step 1 changes to the scratch repository (line 291). Step 2 names `project-documents/user/reviews/<review-file>` (line 298), which exists only in the scratch repository. Step 4 gives no directory. The store and project identity are per directory (line 365; `resolve_store_dir(cwd)`), so step 4's counts match only if it runs in the scratch repository. Step 4 also writes the row as `code / haiku-line-pass` (line 312), but D7's key (line 201) is the recipe name and eight hash characters, printed as `haiku-line-pass [xxxxxxxx]` (src/squadron/benchmark/recall/real_work.py:190).

Fix: state the directory for steps 2–4 and the row label. The flags in steps 1 and 3 exist (`--max-cost`, `--param`), and `metrology.project_id` is a real key (src/squadron/config/keys.py:413).

Reviewer: haiku-xhigh, run 1

### [CONCERN] Verification walkthrough cannot pass as written: show and set address one record per file, and loop rounds share that file

Step 2 expects one `show` to display both the review the reviser answered and the loop's last review (lines 296–300). But `show` and `set` take "the newest record for that review file" (lines 182–183, 342). In a loop, every round saves to the same path (`src/squadron/review/save_target.py:247-248`, with no slice in `fix-reviewed`), and `archive_existing_review` keeps each replaced round under `reviews/archive/`, outside any record (`src/squadron/review/persistence.py:873-927`).

In `fix-reviewed` (`src/squadron/data/pipelines/fix-reviewed.yaml:25-35`), each revise answers the review before it, and the final review is never answered. The `fix` step's review is a different path. So no single `show` reaches the answered round. Step 3 needs one file that holds a reviser answer (to be refused) and an unanswered finding (to be set). That happens only if the reviser skips a finding, which the walkthrough does not control. Step 4 expects the report's Findings to equal "the findings shown in steps 2 and 3", but the report counts every round's record.

P4 is where a reviser answers the final review (its resolve step, `src/squadron/pipeline/loop_resolve.py:59-75`), so the refusal can be demonstrated there. Fix: make `show` list every record for the file in round order, with each record's id; move the refusal check to a P4 run; and state step 4's expected count as the sum of all records for the scratch project.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Finding numbers cannot be recovered from `concern_plus(read_findings(...))`

D3 numbers each finding by its 1-based position in `review_result.findings`. The source the design lists, `concern_plus(read_findings(...))` (line 74), returns `FindingRecord`s with no position. `read_findings` builds them from only `finding_id`, severity, category, location, summary and malformed (`src/squadron/review/addressed/models.py:143-150`), and `concern_plus` filters the list, which shifts any index. An implementer who numbers the filtered list writes numbers the prompt does not show (the prompt numbers `review.findings`, `src/squadron/pipeline/actions/dispatch.py:1005-1035`). Every answer then lands on the wrong finding, and the parser accepts it. Fix: number `result.findings` before filtering, and say so in D3.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Answer grammar guesses outcomes from prefixes, and prose sets `unknown`

Line 155 reads the outcome as "the name the rest of the line starts with", which is a prefix test with no word boundary. `Finding 2: fixedness of the parser` and `Finding 2: wrongly assumed the input is sorted` both read as `fixed` or `wrong`. The plan's criterion (a) says an answer outside the four is recorded `unknown` and "never guessed", so this rule guesses. The separator set (`: - – — . )`) leaves common phrasing unresolved, such as `Finding 2: fixed (parser.py:40)` or `Finding 2: wrong, the case cannot occur`.

Line 154 also makes any line starting `Finding N` an answer. The prose line at line 321 therefore writes `unknown` onto a finding with no answer, where plan criterion (c) says it stays unanswered. Fix: match an outcome only as a whole word followed by end of line or a non-letter. Require a separator after the number (`:` or `-`) before a line counts as an answer. Add test lines for `fixedness`, `wrongly`, `fixed (parser.py:40)` and `wrong, the case cannot occur`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] NOTE-only reviews contradict each other and still reach a reviser

Line 158 says a reply with no answer line logs a WARNING with the unanswered count. Line 334 says a review with only NOTE findings produces "no WARNING from the dispatch." But NOTE-only reviews do reach a reviser. `has_notes` counts any dict finding (`src/squadron/pipeline/loop_resolve.py:54-56`), so a P4 or P6 loop whose final review has only NOTEs runs a resolve step, and a `feedback: review` dispatch with NOTE findings is ordinary. Such a reply has no answer line by design, so one of lines 158 and 334 is wrong on every such run. The instruction at lines 226–227 ("one line for each CONCERN and FAIL finding above") is also empty in that case. Fix: state the condition. With no CONCERN or FAIL finding in scope, the dispatch omits the instruction, parses nothing and logs nothing.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The cited-file check duplicates slice 305's `_diff_touches`

Line 89 adds `cited_file(...)` and `check_fixed(...)` to `fix_check.py`, and D4 (line 173) restates the cited-file rule. Slice 305 already has the same test: `_diff_touches(location, changed_paths)` in `src/squadron/review/addressed/verification.py:24-41`. It uses `location_path` and a suffix comparison, and its docstring says a second implementation would drift (lines 31–33). Plan entry 48, criterion (b), asks for the check "as slice 305's screens test". Fix: make `_diff_touches` public in `review/addressed/` and call it from `fix_check.py`. Only the fallbacks (part file, single input file) are new.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Findings with no location arrive as `unverified`, not absent

Slice 904 normalizes a missing or placeholder location to `UNVERIFIED_LOCATION` = "unverified" (`src/squadron/review/parsers.py:28`, `:32`, `:260-262`). So a finding with no location reaches the record and the reviser's prompt as `unverified`, never absent. D4 says "the finding cites no file" yields `not_checked`, and the single-file fallback applies (lines 171–173). The test lines at 330–331 build findings with no location field. If the sentinel is read as a path, a single-file review's "no location" finding reads `untouched` and the fallback never runs. Any model that omits a location produces this. Fix: read the cited path with `location_path`, which returns None for the sentinel (`parsers.py:278-279`); say that None triggers the fallbacks; add a test line with `location: unverified`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Store and git calls in the async dispatch are not specified to run off the loop

`read_head` (a synchronous `run_git` call), `compute_diff_since` (three git subprocesses) and `record_answers` (store reads and writes) run inside `DispatchAction`, which is async. The design does not say they run through `asyncio.to_thread`. The precedents are explicit: `head_stamp.execute_stamped` calls `read_head` through `to_thread` (`src/squadron/pipeline/head_stamp.py:53-55`), `context_ceiling.py:204` and `:250` do the same, and `review.py:708-709` cites the project async rule. The design's separate HEAD read also duplicates the stamp the executor already takes before and after every DISPATCH (`head_stamp.py:45-59`, `executor.py:1241`, `HEAD_BEFORE_KEY`). Fix: require `to_thread` for all three calls, and either reuse the stamp or say why the read has to precede the agent.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A reviser's answer can overwrite a person's or the monitor's `after_run` outcome

`set` refuses to replace a reviser's answer, and replaces `unanswered`, `unknown` or `after_run` (lines 183–185). Nothing says what a reviser's answer does to an `after_run` answer already on the same finding. Line 106 says `record_answers` "rewrites the record with the outcomes", which could also drop answers it does not repeat. Once the monitor has recorded its decisions (line 187), a later `sq run --resume` that answers the same review can overwrite them silently. Fix: add one precedence rule to D5 and a test line for `after_run` followed by a reviser answer on the same finding.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The monitor's dispositions have no mapping to the four outcomes

Line 187 says Steps 4 and 5 of `/sq:monitor` "record that decision with `sq review outcome set`." Step 4 judges each finding both valid and important, and gives each dropped finding a reason. Step 5 acts on the rest by a fix commit or a filed issue (`commands/sq/monitor.md:72-86`). The design maps none of this onto `fixed`, `wrong`, `intended` or `not-worth-fixing`. Is "not valid" `wrong`? Is "valid but not important" `not-worth-fixing`? Where does a filed issue go? An agent with no mapping chooses differently from run to run, and the `wrong` share, the value the design rests on (line 43), moves with that choice. Fix: give the mapping for each monitor disposition in D5.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Two existing test pins break, and the design does not list them

`tests/pipeline/actions/test_dispatch.py:693-716` asserts the exact feedback prompt: `- [concern] …` lines, then REVISE_GUIDANCE, then the revise line. The numbering (line 148) and the outcome instruction (line 150) break `test_single_file_prompt_is_unchanged`, and `test_fallback_path_appends_revise_guidance` (which asserts the prompt ends with REVISE_GUIDANCE). I have not read the multi-file test at line 734 closely, and it may pin the same line format.

`tests/pipeline/actions/test_review_action_single_file.py:122-132` asserts the exact dict of each finding. Line 192 puts `FINDING_REVIEWERS` on every single-model finding, which breaks that assertion. Neither the Test Cases nor the Success Criteria mention these tests. Fix: list them as tests this slice updates.

Reviewer: haiku-xhigh, run 2

### [CONCERN] D4 says the plan calls an unsupported `fixed` "disputed"; the plan says the opposite

Line 175 says the plan called an unsupported `fixed` "disputed", and that "the plan entry is edited to match." The plan's entry 48 (line 524) says the reverse: a `fixed` the diff contradicts is reported "as 'cited file untouched'", and "the design does not call it disputed: 953 and 305 use that word for a verifier's and a judge's vote." The name already matches the plan, so the plan edit is unnecessary and the stated reason is wrong. Fix: drop the claim and the plan edit, and keep only the sentence on why the name differs from "disputed," citing the plan.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The numbering contract is split across `dispatch.py` and `answers.py`, and `dispatch.py` is 1,405 lines

Line 93 puts the numbering in `_findings_block`, and line 88 puts the parser in `answers.py`. One format is defined in two modules. The design's own note calls `dispatch.py` "far past the file-size guide" (line 363), and it is 1,405 lines (`src/squadron/pipeline/actions/dispatch.py`). The guide asks for about 300 lines per file. Adding the numbering to `_findings_block` (line 1005) makes the largest file larger, and the writer-reader contract lives in two places. Fix: define the finding-line format and the instruction in `answers.py` as one function, for example `format_finding_line(number, ...)`, which both the prompt and the parser tests use. `dispatch.py` only calls it.

Reviewer: haiku-xhigh, run 2

### [NOTE] Prerequisites omit slices the design depends on

Prerequisites say "None" and list 434, 941 and #287. The design also depends on 435 (repeat runs and `repeat_count`, `recipe_merge.py:79`), 437 (the category filter behind "not gated"), and 953 (verifier not-gating, line 60). Add them.

Reviewer: haiku-xhigh, run 1

### [NOTE] Corrupt records and concurrent writes are not addressed

`iter_records` warns and skips corrupt files (src/squadron/metrology/store.py:495–496). So `show` and `set` report "no record" with exit 1, hiding the corruption, and `stats` under-counts with only a WARNING. `set` and `record_answers` each read then rewrite the whole record with no lock, so two concurrent writers lose one update. Line 185 covers a reviser refusing to replace a person's answer, but not a reviser's answer arriving after a person's `after_run` answer. State the behaviour for each.

Reviewer: haiku-xhigh, run 1

### [NOTE] Edge cases missing from Test Cases

A repository with no commits makes `read_head` return `None` (src/squadron/pipeline/head_stamp.py:27–32), and the design says nothing about the base in that case. Add a line: `not_checked`, with a WARNING. A rename in the round is also unhandled. `git diff --name-only` lists only the new path, and the porcelain line reads `old -> new`, so a cited old path reads `untouched`. Add a line or state the limit.

Reviewer: haiku-xhigh, run 1

### [NOTE] Numbering couples the prompt and the record through an index

Numbers come from the review result's findings. `_findings_block` filters to dict findings (dispatch.py:1011–1013), while `read_findings` keeps non-dict entries as unreadable records (src/squadron/review/addressed/models.py:163–171). The two index bases agree only while every finding is a dict, so state the rule. Line 148's shape also drops the existing ` — <part file>` and ` — conflicts with` suffixes (dispatch.py:1028–1032). Say they stay, because split revisions need the part file.

Reviewer: haiku-xhigh, run 1

### [NOTE] A reviewer alias, a user-editable label, is used as a grouping key

The general rules say not to key logic on user-accessible labels. Recipe rows are keyed by name and hash, which is sound. Reviewer rows are keyed by alias, so renaming an alias in a recipe file splits history. Key on a stable identifier, or state the limit in the heading.

Reviewer: haiku-xhigh, run 1

### [NOTE] Size guide and key placement

`src/squadron/pipeline/actions/review.py` is about 960 lines, and the design does not flag it, though it flags `dispatch.py` (line 363). The design puts `OUTCOME_RECORD_KEY` in `review_outputs.py` beside `FINDING_INPUT_FILE`. That module documents itself as the contract for `ActionResult.outputs` keys (lines 1–8), and the record id goes in `metadata` (line 102). Put the metadata key with the other metadata keys.

Reviewer: haiku-xhigh, run 1

### [NOTE] Existing installs log a WARNING on every review with findings when no identity exists

A project with no git remote and no `metrology.project_id` will log a WARNING on each review with CONCERN or FAIL findings after the upgrade. The walkthrough mentions this only for the scratch project. Say so in the CHANGELOG entry.

Reviewer: haiku-xhigh, run 1

### [PASS] Run state keeps review metadata across a pause

`restored_action_results` rebuilds stored `ActionResult` fields (src/squadron/pipeline/state.py:143–159), and `_append_step` stores `dataclasses.asdict(ar)`, which includes `metadata` (state.py:672). The record id therefore survives a pause, as the design says.

Reviewer: haiku-xhigh, run 1

### [PASS] Named interfaces exist with the stated shapes

Checked: `ActionResult.findings` and `metadata` (src/squadron/pipeline/models.py:31–42); `latest_review` and `review_input_files` (review_outputs.py:62, 83); `read_findings` and `concern_plus` (review/addressed/models.py:153, 176); `RoundDiff` and `compute_diff_since` (review/addressed/screens.py:42, 86); `read_head` (pipeline/head_stamp.py:27); `MetrologyStore.write_record`, `load_record`, `iter_records` (metrology/store.py:451, 659, 495); `RunServices.recipe_sink` (pipeline/run_services.py:22); `merge_recipe` (recipes/recipe_merge.py:265). The exception is `reviewer_name`, covered above. `MetrologyRecord` has no `model_config` (metrology/models.py:271), so pydantic's default ignores unknown fields, and older builds skip a new optional `review_outcomes` field, as line 129 says.

Reviewer: haiku-xhigh, run 1

### [NOTE] D1's rationale: the count is stale, and the archive is not mentioned

"The 46 free-text Resolution sections" is out of date. `## Resolution` now matches 53 files under `project-documents/user/reviews/`, 48 of them outside `archive/`. The rationale also says round N's file "is replaced" and its earlier version is "not in git either." `archive_existing_review` keeps each replaced round under `reviews/archive/` (`src/squadron/review/persistence.py:873-927`). The decision holds, but the reason should name the archive, since it is the only on-disk route to earlier rounds (see the walkthrough finding above).

Reviewer: haiku-xhigh, run 2

### [NOTE] The report heading attributes outcomes to "a person's own answer"; the monitor records them too

Line 204 says an outcome "is the reviser's or a person's own answer." Line 187 has `/sq:monitor`, an agent, record outcomes with source `after_run`. The heading should say "the author's or the monitor's own answer."

Reviewer: haiku-xhigh, run 2

### [NOTE] A deferral to an issue counts as `fixed`

`fixed` covers the revise guidance's Cut (line 138). Cut includes "defer it and record the deferral as a GitHub issue" (`src/squadron/pipeline/actions/dispatch.py:494-495`). A deferral leaves the finding unresolved, and `not-worth-fixing` means "left it" (line 141). So the `fixed` count, and its checked share, include deferrals. Decide the rule in D2, for example by recording a deferral as `not-worth-fixing` with the issue in the reason.

Reviewer: haiku-xhigh, run 2

### [NOTE] Uncommitted work before a revise reads as `touched`

The diff base is the HEAD read before the agent (line 173), so work left uncommitted before the revise reads as touched. The three named pipelines commit first. `fix-reviewed` commits the fix before its review (`src/squadron/data/pipelines/fix-reviewed.yaml:17-22`). The phase expansion ends each phase with a commit (`src/squadron/pipeline/steps/phase.py:88`), so P4's draft and P6's implementation are committed before their loops. The check is therefore sound on those pipelines. A pipeline that revises uncommitted work would mark every cited file touched. The heading at line 204 should say the check assumes a committed base.

Reviewer: haiku-xhigh, run 2

### [NOTE] Test-case gaps outside normal use

Each of these needs a line with its expected result:

- `read_head` returns None (no repository, or no commits; `src/squadron/pipeline/head_stamp.py:27-32`). Line 171 does not list this under `not_checked`. Expected: `not_checked`, with a WARNING.
- A new file inside a new directory. `git status --porcelain` lists the directory, not the file (`src/squadron/review/addressed/screens.py:105`), so the cited file reads `untouched`. Expected: `touched`, or the decision to use `-uall`.
- `outcome_store` absent from the context. Line 279 injects one, but no line says what a review does without it. Compare `recipe_sink`'s None rule (`src/squadron/pipeline/actions/review_recipe.py:146-148`).
- A corrupt record file. `iter_records` skips it with a WARNING (`src/squadron/metrology/store.py:216-232`), so `show` prints "no record" and exits 1. Expected: the message should say the record could not be read.
- `set` given an absolute path or a path from a subdirectory. `review_files` are repository-relative (line 241), and no line normalizes the argument.

Reviewer: haiku-xhigh, run 2

### [NOTE] Walkthrough step 1 says to set `metrology.project_id` without giving the command

The command exists: `sq config set --project metrology.project_id <id>` (`src/squadron/config/keys.py:413`, `src/squadron/cli/commands/config.py:35-50`). Name it in the walkthrough. Without it the operator cannot perform step 1 from the text.

Reviewer: haiku-xhigh, run 2

### [NOTE] The development approach writes parser tests before the real-reply fixture exists

Step 2 writes the `parse_answers` tests. Step 5 captures "one real reply" for the fixture. Success criterion line 278 requires the fixture to be a real reply. Move the real-reply test to step 5 and say so, so that step 2's synthetic tests are not taken as meeting the criterion.

Reviewer: haiku-xhigh, run 2

### [NOTE] The resolve step writes two per-finding ledgers

The resolve step still appends a `## Resolution` section with one line per finding (`src/squadron/pipeline/loop_resolve.py:25-31`), and the reply now also carries one outcome line per finding. The reviser writes both, and nothing checks that they agree. Keeping the Resolution section follows plan criterion (e), so this is a cost, not a defect. Note it so the two answers are not treated as one.

Reviewer: haiku-xhigh, run 2

### [NOTE] The real-work label already exists and should be reused

The real-work table already formats the key as `f"{row.recipe} [{row.recipe_hash[:8]}]"` (`src/squadron/benchmark/recall/real_work.py:190`). The report should call that formatter rather than write a second one.

Reviewer: haiku-xhigh, run 2

### [PASS] Older builds ignore outcome records

Checked. `MetrologyRecord` sets no `extra=` option, so pydantic ignores the new optional `review_outcomes` field (`src/squadron/metrology/models.py:271-317`). The envelope docstring already documents this pattern for optional sibling fields (lines 285–287). Readers filter by record type or by their own payload field. For example, `src/squadron/benchmark/recall/recall_store.py:173-174` filters by type. A `review_outcomes` record is therefore ignored by each of them.

Reviewer: haiku-xhigh, run 2

### [PASS] The in-place rewrite is atomic

Checked. `write_record` writes a temp file and then replaces the target (`src/squadron/metrology/store.py:190-203`, `451-460`), so `record_answers`' rewrite cannot leave a partial record. The precedence rule above is still needed.

Reviewer: haiku-xhigh, run 2

### [PASS] The diff helper's layering follows the established direction

Checked. `compute_diff_since` and `RoundDiff` live in `review/addressed/screens.py`. The module's docstring says pipeline code consumes review code and not the reverse (`src/squadron/review/addressed/screens.py:1-16`). The design's pipeline-side use matches that.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 40089 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 155
- Tokens — prompt / cached / cache write / completion / reasoning: 12268201 / 11691749 / 576312 / 322933 / not computed
- Duration: 1453.9 s
- Cost: $1.71
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

- F001 (new feature area in a maintenance slice): rejected. The placement is the Project Manager's, in plan entry 48 beside 953 and 954; the Overview now states that the architecture excludes new feature areas and that the design does not move the slice. No architecture edit.
- F002 (resumed dispatch re-reads HEAD; orphan records): changed. The base is written to the record once as `fix_base` and a resumed dispatch keeps it (D4). The record id is a hash of project, run, step, iteration and input files, so a re-run replaces its record (D1). Test lines added.
- F003 (no exception types): changed. D1 names `MetrologyIdentityError`, `MetrologyStoreError` and `OSError`; anything else propagates. The "never fails a step" line is removed.
- F004 (`reviewer_name` gives a run suffix): changed. D6 uses `ReviewerOutcome.reviewer`; a joined name is sorted.
- F005 (`recipe_review_id` has no source): cut. The field and the join promise are removed; run id, step and iteration are on both records. The recipe name and hash come from the step's `RecipeRef` through `recipe_hash` (D1).
- F006 (columns cannot sum): changed. "Fixed" counts `touched` and `not_checked`; the other column counts `untouched` (D7).
- F007 (overweight): changed. Cut `--json` on `sq stats outcomes`, the "Answered after run" column (now a heading count), the store module (folded into the models module), the separate stats view module, the Patterns section and the ruff/pyright line; the Included list and Data Flow are shortened. Kept `show --json` (the monitor reads it) and the joined reviewer row.
- F008 (dirty tree counted as the round): changed. `fix_base` records whether the tree was clean; when it was not, every `fixed` is `not_checked` (D4).
- F009 (`review/` importing `metrology/`): changed. The vocabulary is in `review/outcomes/vocabulary.py`; metrology imports it.
- F010 (instruction on a path that records nothing): changed. Only `_resolve_feedback_prompt` labels findings and adds the instruction; the implicit path is unchanged and listed as excluded. The tests that change are named in Technical Requirements.
- F011 (monitor cannot record as written): changed. D5 tells it to run `show --json`, match by title and location, and record only the findings listed; NOTE and PASS findings get no outcome.
- F012 (duplicates `location_path`): changed. D4 reads the cited path with `location_path`; it is in Interfaces Required.
- F013 (walkthrough cannot run): changed. Steps 1 to 4 run in the scratch repository, and the row label is `haiku-line-pass [<hash>]`.
- F014 (one record per file, rounds share the file): changed. `show` lists every record for the file, oldest first; `set` writes the newest. The walkthrough shows the fix step's file for the refusal and the loop's file for the rounds, and the report count is the total over all records.
- F015 (numbers not recoverable from `concern_plus`): changed. `numbered(findings)` numbers the dict entries before any filter and is the one source for the prompt and the record (D3). Test line added.
- F016 (prefix guessing; prose sets `unknown`): changed. An answer line needs `:` or a dash after the number, and an outcome matches only as a whole word (D3). Test lines added and the prose case now expects `unanswered`.
- F017 (NOTE-only reviews): changed. With no CONCERN or FAIL finding the prompt is unchanged, nothing is parsed and nothing is logged (D3).
- F018 (duplicates `_diff_touches`): changed. It becomes public `diff_touches` and `check_fixed` calls it; only the fallbacks are new.
- F019 (`unverified` location): changed. `location_path` returning `None` triggers the fallbacks; the test lines use `location: unverified`.
- F020 (blocking calls in the async dispatch): changed. D1 requires `asyncio.to_thread` for the store, `read_head` and `compute_diff_since`; D4 says why the executor's stamp cannot serve.
- F021 (reviser overwriting an `after_run` answer): changed. `record_answers` never replaces an `after_run` answer (D3). Test line added.
- F022 (no mapping for the monitor): changed. D5 has the mapping table.
- F023 (test pins): changed. The two prompt tests that change are listed; single-model finding dicts no longer gain `FINDING_REVIEWERS`, so `test_review_action_single_file.py` is unaffected.
- F024 (D4 misstates the plan): changed. The claim and the plan-edit sentence are removed; D4 says the column name is the plan's.
- F025 (numbering split across modules): changed. Labels, instruction and parser are all in `answers.py`; `dispatch.py` calls it.
- F026 (prerequisites): changed. 435, 437 and 953 are listed and "None" is removed.
- F027 (corrupt records, concurrent writes): the precedence rule is in (F021). Corrupt files and concurrent writers are not addressed: unlikely in normal use.
- F028 (no commits; renames): unreadable HEAD is covered by `fix_base` and has a test line. A rename reading `untouched` is left as a limit of the weak signal.
- F029 (index coupling; suffixes): changed. D3 states the numbering rule and that the part-file and conflict suffixes stay.
- F030 (alias as a grouping key): no change. A renamed alias splits its rows; the recipe table is keyed by hash.
- F031 (size, key placement): changed. `OUTCOME_RECORD_KEY` is in `pipeline/actions/review_outcomes.py`; Special Considerations names `review.py` too.
- F032 (WARNING on every review without an identity): no change.
- F033 (pass): no change.
- F034 (pass): no change.
- F035 (stale count, archive): changed. The count is removed and D1 names `reviews/archive/`.
- F036 (heading wording): changed. The heading names the reviser, a person or the monitor.
- F037 (deferral counts as `fixed`): no change. A deferral that edits the artifact is `fixed`; the monitor's issue with no change is `not-worth-fixing` (D5).
- F038 (uncommitted work reads `touched`): resolved by F008's clean-tree rule.
- F039 (test gaps outside normal use): unreadable HEAD has a test line and a context with no store opens no record. The rest are not added.
- F040 (`metrology.project_id` command): changed. The walkthrough gives the command.
- F041 (fixture sequencing): changed. Step 5 of the approach adds the real-reply test.
- F042 (two ledgers in the resolve step): no change. Plan baseline (e) keeps the Resolution section.
- F043 (real-work label): changed. D7 uses the same function for the label.
- F044 (pass): no change.
- F045 (pass): no change.
- F046 (pass): no change.
