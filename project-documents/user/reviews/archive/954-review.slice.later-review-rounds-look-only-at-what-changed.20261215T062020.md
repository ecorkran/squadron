---
docType: review
layer: project
reviewType: slice
slice: later-review-rounds-look-only-at-what-changed
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: 255f059073cdf93f44dd49f7df673b8c20044404
reviewedBlob: be03fcf09c3424b4a617f5895382c540dc617d3f
reviewedBlobCurrent: false
parentBlob: 61118b2e28e8778c66be6c715c8aa295c100afd9
parentBlobCurrent: true
injected:
  - key: input
    path: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md"
    chars: 35364
    sha256: 321bc9b4dc883203353c0d027429decfa59ebf097eb4397529828f875e2a8b57
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/data/pipelines/P456.yaml"
  - "src/squadron/data/pipelines/findings-addressed-cycle.yaml"
  - "src/squadron/review/models.py"
  - "src/squadron/pipeline/actions/findings_addressed/judge.py"
  - "src/squadron/pipeline/actions/findings_addressed/screens.py"
  - "src/squadron/review/addressed/verification.py"
  - "src/squadron/review/addressed/screens.py"
  - "src/squadron/review/addressed/judge.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/data/templates/code.yaml"
  - "src/squadron/data/templates/judge-findings-addressed.yaml"
  - "src/squadron/stats/review_rounds.py"
  - "src/squadron/metrology/review_outcome_models.py"
  - "src/squadron/pipeline/actions/review_outcomes.py"
  - "src/squadron/review/persistence.py"
  - "tests/review/test_parsers.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/pipeline/steps/review.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/cli/commands/review_revise.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "tests/pipeline/test_review_revise.py"
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/review/builders/code.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/review/addressed/models.py"
  - "src/squadron/pipeline/steps/phase.py"
  - "src/squadron/pipeline/resolver.py"
searches:
  - "list_files **/{review,pipeline,recipes,metrology,config,cli}/**/*.py in /Users/manta/source/repos/manta/squadron/src"
  - "list_files project-documents/user/slices/*maintenance* in /Users/manta/source/repos/manta/squadron"
  - "grep round_scope|on_not_converging|findings-addressed in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/*maintenance* in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep ^(def |class |[A-Z_]+ = |    [A-Z_]+ = )|^\\s*def (compute_diff_since|screen_byte_identical|screen_exact_match|judge_residue|judge_residue_core|verify_outcomes|latest_review|location_path|location_span|location_verified|resolve_slice_diff_range|run_git|diff_touches)\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep judge_residue|location_verified|judge_residue_core|ActionType\\.GATE in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \"step_model\"|step_model= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def resolve_full|def cascade_candidates in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/resolver.py"
  - "grep pipeline_model in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/resolver.py"
  - "grep round_scope|changed_lines|outside_change|carried|earlier_findings|review_range_end|OutsideReason|gating_scope|table_cells|review_rounds in /Users/manta/source/repos/manta/squadron"
  - "grep pipeline_model=|ModelResolver\\(|Resolver\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep round_scope|changed_lines|outside_change|earlier_findings|review_range_end|OutsideReason|gating_scope|table_cells|review_rounds|carried_from|changed_lines_margin in /Users/manta/source/repos/manta/squadron"
  - "grep judge_residue\\(|from squadron\\.pipeline\\.actions\\.findings_addressed\\.judge|recipe_merge import|_cell\\b|_table\\b|from squadron\\.recipes\\.recipe_merge in /Users/manta/source/repos/manta/squadron/tests"
  - "grep judge_residue|_cell|_table|recipe_merge in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep No gating findings|_pr_block|def write_|def save_review_result|def format_review_markdown|Not gating|Disputed|## Findings in /Users/manta/source/repos/manta/squadron/src"
  - "grep stated_verdict|statedVerdict in /Users/manta/source/repos/manta/squadron"
  - "grep template: code|round|loop:|max-revisions|review-model|code-review in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/P56.yaml"
  - "grep --max|def review_code|def code|ReviewAction|run_review_with_profile|review_recipe|def _run|--commit|--files|--diff|slice_diff|max_revisions|revise in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep build_review_revise_definition|round_scope|REVIEW_STEP_NAME in /Users/manta/source/repos/manta/squadron/tests"
  - "grep prior_outputs in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep later-review|later review|round|954|47\\b|953|952|955|carried|earlier in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep ^4[6-8]\\. \\[|^4[6-8]\\.  in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep ^\\d+\\. \\[.\\] \\*\\*\\(9\\d\\d|^\\d+\\. \\[.\\] \\*\\*\\( in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep ^(3[9]|4[0-9]|5[0-9])\\.  in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/* in /Users/manta/source/repos/manta/squadron"
  - "grep spread|single-run|single run in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "grep ^(## |### ) in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "grep \\.findings\\b|review_file|frontmatter|structured_findings|def  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/convergence.py"
  - "grep feedback|def build_|def _feedback|\\.findings|numbered in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/revise_context.py"
  - "grep def [a-z_]*feedback[a-z_]*\\(|def _review_feedback|numbered\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \"unset\"|\"set\"|\"--max-cost\"|\"--validate\"|\"--since\"|\"outcomes\"|\"--json\"|\"--prompt-only\"|\"--dry-run\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep review.(pass|concerns_or_better|max_file_size_bytes)|\\\"review\\.[a-z_.]+\\\"|changed_lines in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep outcomes|def stats_outcomes|command\\(\\\"outcomes|@.*outcomes in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/stats.py"
  - "grep since in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/stats.py"
  - "grep diff_exclude_patterns in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep from squadron\\.pipeline|import squadron\\.pipeline in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep \"(RoundDiff|compute_diff_since|screen_byte_identical|judge_residue_core|verify_outcomes|FindingStatus)\" in /Users/manta/source/repos/manta/squadron/src/squadron/review/addressed/__init__.py"
  - "grep to_dict\\(\\)\\.keys\\(\\)|set\\(.*to_dict\\(\\)\\)|== set\\(payload|EXPECTED_KEYS|_JSON_KEYS|model_fields|model_dump\\(\\)\\s*== in /Users/manta/source/repos/manta/squadron/tests"
  - "grep frontmatter\\[?.*\\]? ==|expected_frontmatter|== \\{\\s*$ in /Users/manta/source/repos/manta/squadron/tests/review/test_persistence.py"
  - "list_files * in /Users/manta/.config/squadron/martian-20261122"
  - "list_files project-documents/user/reference/review-recall-results/ANSWERS.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep ActionType\\.REVIEW|review_action|\"review\"\\)|config\\.get\\(\"review\"|\\[\"review\"\\] in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep \\.validate\\(|validate_definition|def validate_pipeline|def load_pipeline|validate_steps in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep validate_pipeline\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep template_name=\"code\"|template=\"code\"|\"code\"\\)|BuiltinReviewTemplate\\.CODE in /Users/manta/source/repos/manta/squadron/tests"
  - "grep EmptyDiffError|EmptyScopeError|ALL_EXCLUDED|NO_CHANGES|reviewing the unfiltered|matched the exclusion in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def resolve_slice_diff_range|def run_git|def compute_diff_since|class RoundDiff|def screen_byte_identical|def judge_residue|def verify_outcomes|class FindingStatus|def location_path|def location_span|UNVERIFIED_LOCATION\\s*=|def location_verified|def latest_review|def screen_exact_match|def diff_touc\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/architecture/900-slices* in ."
  - "list_files project-documents/user/slices/*.md in ."
  - "grep def resolve_slice_diff_range|def run_git|def compute_diff_since|class RoundDiff|def screen_byte_identical|def judge_residue|def verify_outcomes|class FindingStatus|def location_path|def location_span|UNVERIFIED_LOCATION\\s*=|def location_verified|def latest_review|def screen_exact_match|def diff_touc\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/review/**/*.py in ."
  - "list_files src/squadron/pipeline/actions/**/*.py in ."
  - "grep findings-addressed|on_not_converging|round_scope|step_model in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep review|loop|gate|on_not_converging|findings-addressed|review-model in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep findings-addressed|on_not_converging|def _validate|raise .*Error|ConcernsOrLoop|policy in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "list_files src/squadron/pipeline/steps/*.py in ."
  - "grep iteration|metadata|resolve_slice_diff_range|diff|def |findings|ActionResult\\(|run_git|to_thread|recipe in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep def |AuthorOutcome\\.|\\.findings|outcome|fixed|counted|for_project in /Users/manta/source/repos/manta/squadron/src/squadron/stats/outcome_report.py"
  - "grep VerdictSource\\.DERIVED|stated_verdict|def derive_verdict|def _derive|def raise_verdict|def apply_worst in /Users/manta/source/repos/manta/squadron/src"
  - "grep _check_diff_membership|location_verified\\s*=|def location_verified|location_verified|def _verify_location|UNVERIFIED_LOCATION in /Users/manta/source/repos/manta/squadron/src/squadron/review/parsers.py"
  - "grep No gating findings|## Findings|Not gating|conflicts-with|conflicts_with|_cell\\(|_table\\(|def _findings_section|def _write_findings|def render_findings|def _finding_lines|def _findings_block in /Users/manta/source/repos/manta/squadron/src"
  - "grep diff_exclude_patterns|name: diff|required_inputs|optional_inputs|^\\s+- name: |def _pr_block|def build_code|def _diff in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/code.yaml"
  - "grep def _pr_block|def build_code|_pr_block\\(|def build_|earlier|fenced|``` in /Users/manta/source/repos/manta/squadron/src/squadron/review/builders/code.py"
  - "grep review\\.(changed_lines|gating|margin|outcome)|review\\.[a-z_]+'?\\s*[,:=]|\"review\\. in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep \"--commit\"|\"--max\"|\"--validate\"|\"--max-cost\"|\"--since\"|def review_code|def code\\(|def _code|unset|\"--json\"|\"-v\"|\"--files\"|\"--diff\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep P6|loop|_max_rounds|def _review_loop|def _code_loop|revise_review|resolve_slice_diff_range|--commit|commit\\}|\\^\\.\\.|\\.\\.\\{|sha\\^|\\^\\} in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep def run_review_revise|P6|loop|execute|Pipeline|ActionResult|prior_outputs|round_scope|_LOOP|steps in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_revise.py"
  - "grep P6|def |\"review\"|StepTypeName\\.REVIEW|template|round_scope|max-revisions|load_pipeline|builtin in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/review_revise.py"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/**/* in ."
  - "grep spread|known bugs|14 |ten original|ten cases|hit rule|hits?\\b.*rule|single-run|points in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/{convert.py,ANSWERS.yaml,RESULTS.md,README.md,run_review.sh} in ."
  - "list_files **/*.md in /Users/manta/.config/squadron/martian-20261122"
  - "grep 14 known|known bugs|hit rule|runbook|hit\\b.*(adjacent|real)|\\b10\\b.*cases|ten original in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "list_files project-documents/user/reference/**/ANSWERS.yaml in ."
  - "grep ANSWERS in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep #395|snapshot|write-tree|def resolve_slice_diff_range|def commit_diff_spec|def normalize_diff_spec|def assert_reviewable_scope|def extract_diff_paths|def changed_files|--no-ext-diff|def working_tree|GIT_INDEX_FILE in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep findings|structured_findings|\\.metadata|def  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/convergence.py"
  - "grep findings|structured_findings|finding_reviewers|not_gating|def run_recipe_part|def to_action_result|ActionResult\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_recipe.py"
  - "grep step_model in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def resolve_full|def resolve\\b|explicit|step_model in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/resolver.py"
  - "grep pipeline_model=|pipeline_model =  in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep 954|later review|round|baseline|\\(a\\)|\\(b\\)|\\(c\\)|\\(d\\)|changed lines|pre-existing|nightly in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep ^(4[5-9])\\. |954-slice|later-review|later review rounds|look only at what changed in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep .{0,60}(954|\\b47\\b).{0,160} in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep finding_reviewers|not_gating=|not_gating: in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep from squadron\\.pipeline|import squadron\\.pipeline in /Users/manta/source/repos/manta/squadron/src/squadron/review/addressed"
  - "grep ^model:|^name:|^diff|^inputs|optional|required|  - name: in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/judge-findings-addressed.yaml"
  - "grep NO_GATING_FINDINGS_LINE|No gating findings|No specific findings|from squadron\\.recipes\\.recipe_merge import .*(_cell|_table)|recipe_merge\\._table|recipe_merge\\._cell|judge_residue|ActionType\\.GATE.*judge|finding_reviewers=|_finding_dicts|NOT_GATING_HEADING|stated_verdict in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\bround_scope\\b|known_keys|_KNOWN_KEYS|expand\\(.*review|\"review\": \\{|\\bon_not_converging\\b.*P6|P6\\.yaml|P56\\.yaml|P456\\.yaml in /Users/manta/source/repos/manta/squadron/tests"
  - "grep build_review_revise_definition|review_revise in /Users/manta/source/repos/manta/squadron/tests"
  - "grep review|REVIEW in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_known_keys.py"
  - "grep config ==|== body|body_review|review_config|\\.config ==|assert .*steps\\[0\\] in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_review_revise.py"
  - "grep keys\\(\\) ==|set\\(.*to_dict|sorted\\(.*to_dict|== \\{\"verdict\"|payload\\.keys\\(\\)|assert set\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep BuiltinReviewTemplate\\.CODE|\"code\"|P6|round_scope|\\.config\\[ in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_review_revise_integration.py"
  - "grep judge_residue\\(|ActionType\\.GATE|require_capture|usage_capture= in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_findings_addressed_judge.py"
  - "grep OutcomeFinding\\(|model_dump\\(\\) ==|model_dump\\(\\)\\[|\\.findings\\[0\\]\\.model_dump|\"findings\": \\[\\{ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep metadata in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep action_results|ActionResult|\\\"outputs\\\"|outputs=|prior_outputs|def _action_result|def .*action_result in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
turns: 183
promptTokens: 19683127
cachedTokens: 19088061
cacheWriteTokens: 594856
completionTokens: 321570
durationSeconds: 1499.7
costUsd: 2.051984
runId: run-20261215-p4-99ed27f3
squadronVersion: 0.25.14
findings:
  - id: F001
    severity: fail
    category: integration
    summary: "Moving a finding out of a recipe review breaks the step"
    location: "src/squadron/pipeline/actions/review.py:931"
  - id: F002
    severity: fail
    category: correctness
    summary: "A round with nothing reviewable is refused by existing guards, not sent to the judge"
    location: "src/squadron/pipeline/actions/review.py:564"
  - id: F003
    severity: fail
    category: alignment
    summary: "D9 accepts a first-round recall drop that plan entry 47 forbids"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:268"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F004
    severity: concern
    category: correctness
    summary: "The judge's model is not the template's model on the review path"
    location: "src/squadron/pipeline/actions/findings_addressed/judge.py:48-54"
  - id: F005
    severity: concern
    category: correctness
    summary: "A single-model review whose findings all move is reported as \"No specific findings.\""
    location: "src/squadron/review/persistence.py:798"
  - id: F006
    severity: concern
    category: integration
    summary: "`round_scope` must be forwarded by `expand()`, not just recognized"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:108"
  - id: F007
    severity: concern
    category: correctness
    summary: "Later answers to carried findings are never counted"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:249"
  - id: F008
    severity: concern
    category: proportionality
    summary: "The design is heavier than a maintenance slice should be, and it does not revert per change"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:331-364"
    conflictsWith: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
  - id: F009
    severity: concern
    category: correctness
    summary: "The reviewer prompt for changes 2 and 3 is not designed"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:41"
  - id: F010
    severity: concern
    category: correctness
    summary: "`stated_verdict` already has a different contract"
    location: "src/squadron/review/models.py:244"
  - id: F011
    severity: concern
    category: correctness
    summary: "D1's rule and its test disagree for a line past the end of an untouched file"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:157"
  - id: F012
    severity: concern
    category: testing
    summary: "D1's margin test has an arithmetic error"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:407"
  - id: F013
    severity: concern
    category: integration
    summary: "Several \"Interfaces Required\" and component claims about existing code are wrong"
    location: "src/squadron/review/models.py:109"
  - id: F014
    severity: concern
    category: testing
    summary: "Changing `judge_residue`'s signature breaks nine existing test calls"
    location: "tests/pipeline/test_findings_addressed_judge.py:185"
  - id: F015
    severity: concern
    category: integration
    summary: "The reviser's feedback owner is missing from the component table"
    location: "src/squadron/pipeline/actions/dispatch.py:1026"
  - id: F016
    severity: concern
    category: integration
    summary: "`move_outside` has four call paths and the design names no common entry point"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:181"
  - id: F017
    severity: fail
    category: correctness
    summary: "`sq review code --max N` refuses to load once P6 carries `round_scope`"
    location: "src/squadron/pipeline/review_revise.py:61-65"
  - id: F018
    severity: concern
    category: scope
    summary: "Change 1 reaches loops the plan does not name, and the design contradicts itself on recipes"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:66"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F019
    severity: concern
    category: scope
    summary: "The design says both that no code loop gains `on_not_converging` and that a round_scope loop may set it"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:198"
  - id: F020
    severity: note
    category: documentation
    summary: "Frontmatter dependencies omit 953 and 941"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:6-10"
  - id: F021
    severity: note
    category: integration
    summary: "The composed `--max` review step copies `round_scope` into a step outside any loop"
    location: "src/squadron/pipeline/review_revise.py:62-65"
  - id: F022
    severity: note
    category: documentation
    summary: "`review_rounds` shares a name with an existing stats module"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:105"
  - id: F023
    severity: note
    category: correctness
    summary: "`earlier_findings` has no size bound, unlike the PR block it is said to mirror"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:103"
  - id: F024
    severity: note
    category: testing
    summary: "Count-0 hunks need an explicit rule"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:150"
  - id: F025
    severity: note
    category: documentation
    summary: "The ANSWERS.yaml path is ambiguous"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:271"
  - id: F026
    severity: note
    category: testing
    summary: "D9 needs inputs that exist only on this machine"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:80"
  - id: F027
    severity: note
    category: scope
    summary: "D3 widens change 1 beyond the pipelines plan entry 47 names"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:181"
  - id: F028
    severity: note
    category: correctness
    summary: "The open check's inputs are not defined for the new findings"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:226"
  - id: F029
    severity: note
    category: under-specification
    summary: "The verdict rule must not overwrite the existing `stated_verdict`, and must run before the recipe save"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:172"
  - id: F030
    severity: note
    category: under-specification
    summary: "D1's \"not in the diff\" set must be the unfiltered one"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:155"
  - id: F031
    severity: note
    category: under-specification
    summary: "`compute_diff_since` measures to the working tree, not to this review's range end"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:216"
  - id: F032
    severity: note
    category: accuracy
    summary: "Interface list names a field and a private helper"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:84"
  - id: F033
    severity: note
    category: under-specification
    summary: "`review_range_end` needs a rule for reading the range end"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:205"
  - id: F034
    severity: note
    category: under-specification
    summary: "The `carried-from:` tag needs the same fusion handling as `conflicts-with:`"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:102"
  - id: F035
    severity: note
    category: under-specification
    summary: "Finding ids collide between earlier and new findings"
    location: "src/squadron/review/models.py:527-543"
  - id: F036
    severity: note
    category: integration
    summary: "Installations with a `code.yaml` override do not get the template change"
    location: "src/squadron/data/templates/code.yaml:101"
  - id: F037
    severity: note
    category: integration
    summary: "Changing `judge_residue`'s signature breaks 12 existing call sites"
    location: "tests/pipeline/test_findings_addressed_judge.py:185"
  - id: F038
    severity: note
    category: verification
    summary: "Walkthrough step 5 refuses the copy for the wrong reason"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:394"
  - id: F039
    severity: note
    category: accuracy
    summary: "The ANSWERS.yaml path is not given"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:271"
  - id: F040
    severity: note
    category: accuracy
    summary: "`dateUpdated` is after today's date"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:13"
  - id: F041
    severity: note
    category: structure
    summary: "New code is added to files already past the size guideline"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:106"
  - id: F042
    severity: note
    category: test-coverage
    summary: "Test Cases are missing lines for behavior the design decides"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:404"
  - id: F043
    severity: note
    category: failure-modes
    summary: "Failure handling for the round range and `review_range_end` is not stated"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:205"
  - id: F044
    severity: pass
    category: accuracy
    summary: "The `round_scope` targets match the loops"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:112"
  - id: F045
    severity: pass
    category: accuracy
    summary: "Run state keeps `ActionResult.metadata` across a resume"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:140"
  - id: F046
    severity: pass
    category: accuracy
    summary: "The open-check mapping matches the screens, verification and judge code"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:223"
---

# Review: slice — slice 954

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 25 findings | $1.0581 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 29 findings | $0.9904 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 27 → 19 findings | $0.0035 |

## Findings

### [FAIL] Moving a finding out of a recipe review breaks the step

D2 (design:168) says every consumer of `findings` is correct with no change. That is false for recipe reviews. `_finding_dicts` zips `structured_findings` with `result.recipe.finding_reviewers` using `strict=True` (review.py:931-932), and `finding_reviewers` is documented as one entry per `ReviewResult.findings` (review/models.py:205-208). `move_outside` as written removes a finding from `findings` only, so the zip raises `ValueError` and the step fails. P6, P56 and P456 all review code with the recipe `haiku-line-pass` (P6.yaml:14), so this reaches the shipped loops.

The same move leaves `RecipeReviewInfo.not_gating` (frozen, models.py:191-205) and the pre-rendered `stage_section` counting the moved finding. That count drives the "No gating findings" branch (persistence.py:798-799). `to_action_result` reads `result.verdict` (review.py:697). The design must place `move_outside` inside `_run_recipe_part` before `save` and `to_action_result`, and must update `finding_reviewers`, `not_gating` and the stage section (or re-run the merge).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Recipe reviews crash when a finding moves outside the change" (src/squadron/pipeline/actions/review.py:924-934)

Design line 168 says every consumer of `findings` is correct with no change. It is not. `RecipeReviewInfo.finding_reviewers` is a tuple aligned one-to-one with `ReviewResult.findings` (src/squadron/review/models.py:208), built in src/squadron/recipes/recipe_merge.py:282 and 307. `_finding_dicts` zips `structured_findings` with it under `strict=True`. Moving a finding out of `findings` (lines 171, 173) without removing its reviewer entry raises ValueError. `execute` turns that into a failed review (review.py:254-256). The recipe path runs through `to_action_result` → `_part_result` (review.py:695-698), and P6 uses the `haiku-line-pass` recipe (P6.yaml:14). Fix: `move_outside` must drop the matching `finding_reviewers` entries, and the recipe's `not_gating` count must include moved findings (line 173). Add a Test Cases line for a recipe review with one moved finding.

### [FAIL] A round with nothing reviewable is refused by existing guards, not sent to the judge

D5 (design:209) and Test Cases (design:426-427) require that a round range with no changed file makes no reviewer call, and that the open check still runs. The code does neither:
- `_resolve_rules` calls `assert_reviewable_scope` before any model call (review.py:563-564). With no changed file it raises `EmptyScopeError(NO_CHANGES)` (review/git_utils.py:595-601), and `execute` turns that into a failed step (review.py:226-243). A reviser that changed nothing is a normal case, since D6 plans for it, so the loop fails instead of recording every earlier finding open.
- For a range that changes only excluded files, the guard passes. In the pipeline path, `diff_exclude_patterns` reaches `_resolve_rules` only from params (review.py:497-499, 552), and P6 sets none. `run_review_with_profile` then applies the template's patterns, finds nothing, and reviews the unfiltered diff (review/review_client.py:216-232, the #265 path). The reviewer is called on a docs-only round. If no file is left, it raises `EmptyDiffError` (review_client.py:233-237).
- Tests pin these guards (tests/cli/test_review_empty_scope.py:158-164; tests/review/test_git_utils.py:762-782). The bypass must apply only to round ranges, and first reviews must keep refusing.
- Not designed: an earlier end that no longer resolves (a snapshot tree pruned by gc, or a rebased base). `assert_reviewable_scope` raises `UNCOMPUTABLE` and the step fails. D3 covers only changed-line failures.

D5 should name the short-circuit that runs before `_resolve_rules` and `run_review_with_profile` for round ranges, and say what happens when the earlier end cannot be resolved.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "An empty round range fails the review step instead of skipping the reviewer" (src/squadron/pipeline/actions/review.py:338)

Design line 209 says a round range with no reviewable file makes no reviewer call. But `_review` calls `_resolve_rules` at line 338, before `_run_part`. For any diff, `_resolve_rules` calls `assert_reviewable_scope` (review.py:563-564; src/squadron/review/git_utils.py:567-572), which raises EmptyScopeError. `execute` converts EmptyScopeError into a failed result (review.py:227-243, 258-289). `review_rounds` must return before line 338, and the design should say so. Test case line 426 would fail as written.

### [FAIL] D9 accepts a first-round recall drop that plan entry 47 forbids

Plan entry 47, criterion (e), requires that the template change "is scored on the recall sets before it ships, and first-round recall does not drop" (900-slices line 522). D9 ships the paragraph when mean public recall is "no more than 2.5 points below" the old template's. The 2.5 is half the single-run spread that RESULTS.md records (20261122-martian/RESULTS.md:71-79, 511), so the number is grounded. It is still a tolerance, and the plan says a design may add to its criteria but not weaken them. Either D9's rule becomes no-drop, or entry 47 is amended first.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D9's tolerance weakens plan baseline (e)" (project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:268)

Plan entry 47 says the template change "is scored on the recall sets before it ships, and first-round recall does not drop," and that a design "may add to [the baseline criteria], not weaken them." Line 268 ships the paragraph with a public-set recall drop of up to 2.5 points. The 2.5 points is half of RESULTS.md's single-run spread (RESULTS.md line 79), so it is a noise allowance and not the baseline. Either require no drop in mean recall, with the noise caveat stated, or take the tolerance to the Project Manager as a change to baseline (e).

### [CONCERN] The judge's model is not the template's model on the review path

D6 (design:219) says the judge's model is `judge.findings-addressed`'s own. `_resolve_model` does not do that. It tries a `judge:` block model, then `step_model`, then `resolve_full(block_model, step_model)`, and uses the template's model only on `ModelResolutionError`. A review step has no `judge:` block, so the resolver cascade runs first and reaches the CLI override (`sq run -m`), the pipeline model and config defaults (resolver.py:145-150) before the template's `sonnet` (judge-findings-addressed.yaml:52). The review path must pass the template model first, or the judge runs on whatever `-m` or config resolves to.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The judge does not use the template's model" (src/squadron/pipeline/actions/findings_addressed/judge.py:41-54)

Design line 219 says the judge uses the `judge.findings-addressed` template's own model (`sonnet`, judge-findings-addressed.yaml:52). `_resolve_model` tries the `judge:` block, then `step_model`, then `resolver.resolve_full(None, None)`. That cascade is CLI override, pipeline model, then config default (src/squadron/pipeline/resolver.py:124-150). The template model is used only if the cascade raises ModelResolutionError. A review action has no `judge:` block (steps/review.py:81-90), so the judge runs on the run's `-m` override or the config default. Design line 107 changes only the ActionType. State that the review path passes the template model explicitly, and add a test that checks the model.

### [CONCERN] A single-model review whose findings all move is reported as "No specific findings."

D2 (design:173) says the Findings section holds the "No gating findings" line when every finding moves. The writer reaches that line only for a recipe with `not_gating > 0` (persistence.py:798-799). A single-model review with empty `findings` and `fallback_used` False falls through to "No specific findings." (persistence.py:823-824). That contradicts the Outside table, and it is the false cleanliness claim issue #72 removed. The line's text (persistence.py:239) also ends "(see the Recipe section)", which does not exist for single-model reviews. Both the branch and the text need changing.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A single-model review whose findings all moved shows "No specific findings."" (src/squadron/review/persistence.py:798-824)

Design line 173 asks for the "No gating findings" line when every finding moved. Persistence writes that line only when `recipe is not None and recipe.not_gating > 0` (persistence.py:798-799). A single-model review with every finding outside the change reaches `else: "No specific findings."` (persistence.py:823-824), which claims a clean review. The constant also says "(see the Recipe section)" (persistence.py:239), which is wrong for a single-model review. Change the condition and the text.

### [CONCERN] `round_scope` must be forwarded by `expand()`, not just recognized

The design adds `round_scope` as a known key in `pipeline/steps/review.py`. `ReviewStepType.expand()` builds the action's params from a fixed set of keys (steps/review.py:81-89), and `known_keys` admits the key only during validation. Unless `expand()` copies `round_scope` into the review dict, the key passes validation and is then dropped. P6 would silently run whole-diff rounds, and the integration requirement at design:363 would catch that only in a live run. The design must name the forwarding.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`round_scope` is silently dropped before it reaches the review action" (src/squadron/pipeline/steps/review.py:81-90)

`ReviewStepType.expand` copies only template, model, slice, judge and allowed_tools into the action's config. A `round_scope` key on the step is therefore ignored without error, so changes 2 and 3 never run. Design line 108 lists "known key and validation" only. Refusals (1) (template takes no `diff`) and (2) (outside a loop body) need information `ReviewStepType.validate` does not have (steps/review.py:24-64). Say where each refusal lives: (1) and (2) in loop or pipeline validation, next to `_validate_findings_addressed_gates` (src/squadron/pipeline/steps/loop.py:404-472). Refusal (3) belongs there too.

### [CONCERN] Later answers to carried findings are never counted

D8 counts a carried finding "at the review that raised it, with the outcome the reviser gave it there". But D7 (line 242) makes the reviser answer carried findings "like any other", so a later answer is never counted. The Value section (line 48) and walkthrough step 6 (lines 397-401) measure the slice with `sq stats outcomes`. A finding fixed in round 2, after a round-1 "fixed" that the judge contradicted, would still show round 1's answer. Count the last answer per carried finding, or report carried answers separately. "Not reported in this slice" (line 249) does not cover this.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Carried findings are counted at the round that first raised them" (project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:249)

D8 counts a finding once, "at the review that raised it, with the outcome the reviser gave it there." But the reviser's answer is recorded only on the latest review (`record_answers`, src/squadron/pipeline/actions/review_outcomes.py:105-120), and the report counts each record's findings (src/squadron/stats/outcome_report.py:106-110). A finding raised in round 0, carried, then fixed in round 1 is counted with round 0's answer, usually "not fixed." Round 1's "fixed" is never counted. The slice measures itself with this report (Value, line 48; walkthrough step 6, line 401), so the count is biased against the change. Count the last review that carries the finding, or report both answers.

### [CONCERN] The design is heavier than a maintenance slice should be, and it does not revert per change

The architecture asks for a "lighter-weight" design given the maintenance nature (900-arch lines 38-41). This design runs 473 lines, has ten decisions, a 17-row component table and a roughly 260-review measurement campaign. Cuts that keep the required behavior:
- **Value (lines 48-50)** restates plan entry 47's figures. Keep one sentence.
- **Success Criteria (331-364), Verification Walkthrough (366-402) and Test Cases (404-439)** state the same behaviors three times. Keep Test Cases for edge cases and one line per requirement.
- **D9's "Also recorded" (line 269), walkthrough step 7 (line 402) and success line 350** all describe the same RESULTS.md section. Keep one.
- **Special Considerations on `asyncio.to_thread` (line 472)** restates the project's async rule.
- **Interfaces Required (84-88)** lists sixteen names. Keep only the new imports.

On grouping: changes 2 and 3 import change 1's changed-line ranges and `move_outside` (design:129). So change 1 cannot be reverted without touching them. Change 4 reverts alone (D9). The architecture's validity condition for grouped slices is "can be reverted without touching the others" (900-arch line 39). Either state that the slice is one unit, or split it at change 1's commit.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The design is sized as a feature, not a lighter-weight maintenance slice" (project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md)

Architecture 900 asks for maintenance slices to be "lighter-weight given the maintenance nature" (line 41) and sized "by process cost" (line 38). This design has ten decisions, about 25 module and table touches (lines 94-112), a measurement of about 260 recipe reviews plus judge calls (line 471), and effort 4/5. Cuts that still meet the plan:
- D10 (lines 273-276) restates Excluded (line 65) and D4's refusal (lines 194, 437). Keep one line.
- Walkthrough steps 5 and 6 (lines 392-401) repeat Test Cases 436-439 and criterion 347. Keep steps 1, 3, 4 and 7.
- Component Structure, Data Flow and State Management (lines 94-143) restate D1–D8.
- "Provides to Other Slices" (line 321), "usable by any later rule," is speculative.
- `review.changed_lines_margin` (lines 111, 311): one constant, defined once, meets the need. A config key is a user-visible surface nothing requires.
- Interfaces Required (lines 84-88) repeats code signatures.

Larger option: line 462 says change 1 "is complete and usable alone," and architecture line 39 allows items that revert separately. Ship change 1 first and split changes 2–4, with D9, into a second slice.

### [CONCERN] The reviewer prompt for changes 2 and 3 is not designed

The design says a later review is "told not to raise them again" (line 41) and that "the reviewer was told to report only on the round's changes" (line 208). Neither instruction has text, a placement or a test. The only prompt text designed is D9's paragraph (lines 256-259). The current builder says to run `git diff {diff}` and "review those files for quality and correctness" (review/builders/code.py:86-98), which is a whole-file instruction. Without the new instruction, changes 2 and 3 do not change what the reviewer does. The design should give the round-mode text, where it lives (builder or template), and a prompt-builder test.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `stated_verdict` already has a different contract

D2 (design:172) says `stated_verdict` "keeps the reviewer's" when the verdict is lowered. The field is documented the other way: it is set only when squadron raised a milder verdict (models.py:244-246; #408, CHANGELOG.md:163, "never milder than its worst finding"). A harsher stated verdict is kept with `stated_verdict` None (tests/review/test_parsers.py:1869-1877). The value is also written to frontmatter (persistence.py:497-498) and JSON (models.py:484). Under D2, a PASS would carry `statedVerdict: FAIL`, which reads as "the verdict was raised", the opposite of what happened. The design needs a new field, or an explicit change to the #408 contract and its tests.

Reviewer: haiku-xhigh, run 1

### [CONCERN] D1's rule and its test disagree for a line past the end of an untouched file

D1 moves any finding that names an existing file outside the diff (line 155). It also keeps gating any finding with `location_verified` false (line 157). `location_verified` is False when the cited line is past the end of an existing file (review/parsers.py:494-504), and that is a file outside the diff. The two rules conflict for that case. Test line 410 expects outside, and test line 415 expects gating, with no stated precedence. The design should say that `location_verified` False gates first, which also matches the parser's own description of it as a hallucination signature (parsers.py:444-447).

Reviewer: haiku-xhigh, run 1

### [CONCERN] D1's margin test has an arithmetic error

With margin 3, the cited span for line 48 widens to [45, 51]. That does not overlap the hunk [40, 44], so a finding at 48 is outside, not gating. The last line that still gates with margin 3 is 47. As written, the test fails against D1's own rule.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Several "Interfaces Required" and component claims about existing code are wrong

- design:85 lists `location_verified` as a function exported by `review.parsers`. It is a field on `ReviewFinding` (models.py:109), and parsers.py only assigns it.
- design:84 lists "the working-tree snapshot" as a `review.git_utils` interface. The only one is the private `_snapshot_working_tree` (review/git_utils.py:662), which D5 needs public.
- design:114 says `review/rounds/` has no pipeline import "as `review/addressed/` has none". `review/addressed/models.py:17-21` imports `ActionResult` under `TYPE_CHECKING`, which is allowed, so the statement is inexact.
- design:88 gives `latest_review(prior_outputs)`. The function takes a list of results (review_outputs.py:64), and callers pass `list(context.prior_outputs.values())`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Changing `judge_residue`'s signature breaks nine existing test calls

design:107 says `judge_residue` will take the action type for usage capture instead of naming `ActionType.GATE`. The current call is at judge.py:104. Every existing call in tests/pipeline/test_findings_addressed_judge.py (lines 185, 206, 218, 234, 264, 281, 299, 466, 485) passes no action type. A new required parameter fails all nine. Make it keyword-only with the gate's type as the default, or list the test updates.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The reviser's feedback owner is missing from the component table

D7 (design:242) says the feedback block labels carried findings. That block is built in `dispatch.py::_findings_block` from `numbered(review.findings)` (dispatch.py:1017-1051). The component table (design:94-112) names no dispatch module, so the label has no owner. The same function also builds the outcome answer block (`labelled=answered`), so the carried label and the outcome numbering must agree.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `move_outside` has four call paths and the design names no common entry point

D3 says `sq review code` and every pipeline review apply D1 and D2, and that a person's verdict equals the pipeline's. There are four paths: ReviewAction single-model, ReviewAction recipe, the CLI single-model call (cli/commands/review.py:980 calls `run_review_with_profile` directly and does not go through ReviewAction), and the CLI recipe path. The component table lists `move_outside` for the CLI and pipeline separately and names no shared entry point. Without one, the rule, the table, the git-failure WARNING and the verdict re-derivation will be written four times. Name one function that takes a `ReviewResult` and a range and returns the moved result, and call it from each path.

Reviewer: haiku-xhigh, run 1

### [FAIL] `sq review code --max N` refuses to load once P6 carries `round_scope`

Design line 188 says `--max N` "copies P6's loop body … so it gets the same." The copy is wider than that. `build_review_revise_definition` uses the loop body's review config for the standalone review step that runs before the loop (`copy.deepcopy(review_config)`, line 64), as well as for the loop body. Once P6's loop review carries `round_scope: changes` (P6.yaml:42), the standalone review does too. D4 refuses that outside a loop body (design line 195), so walkthrough step 3 (lines 384-386) fails at load. The builder must strip `round_scope` from the standalone step. The existing test at tests/pipeline/test_review_revise.py:61-68 covers only the slice kind, so no test catches this for the code kind.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Change 1 reaches loops the plan does not name, and the design contradicts itself on recipes

Plan entry 47 says the slice "brings the four to the shipped code review loops (P6, P56, P456)." The Overview (line 37) says the same. D3 (line 181) and Excluded (line 66) apply change 1 to every code review with a diff, including the implement, implement-plan and fix-reviewed loops ("Change 1 applies to them"). The plan leaves `sq review code` outside a loop to the design, but names none of those loops. Also, Excluded line 67 says "No recipe file … changes," yet line 99 moves `_cell` and `_table` out of `recipes/recipe_merge.py`, and the F1 fix touches that file too. Narrow D3 or widen the Overview, and correct line 67.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The design says both that no code loop gains `on_not_converging` and that a round_scope loop may set it

Excluded line 69 says no code loop gains `on_not_converging` here. D4 line 198 says a loop with `round_scope` "has no gate in its body, so slice 952 D4 lets it set `on_not_converging`." A reader cannot tell whether P6, P56 or P456 gets the key. Decide and say so. The existing validation allows it, refusing only a gate in the body (src/squadron/pipeline/steps/loop.py:225-247).

Reviewer: haiku-xhigh, run 2

### [NOTE] Frontmatter dependencies omit 953 and 941

The body relies on 953's verify stage (lines 176, 329), on 953 D8's scripts (line 263), and on 941's `--max` loop copy (line 188). The frontmatter lists 305, 437, 952 and 955, and plan entry 47 lists 305, 437 and 952. All are complete, so nothing blocks. The list should match what the design uses.

Reviewer: haiku-xhigh, run 1

### [NOTE] The composed `--max` review step copies `round_scope` into a step outside any loop

`build_review_revise_definition` copies the loop body's review config into the top-level review step. Once P6's loop review carries `round_scope: changes`, the copy does too, and D4 (design:194-196) refuses that outside a loop. `sq review --max` does not call `validate_pipeline`, and the leading review is iteration 0, so the key is inert at run time. The design should say the copy drops the key, so the two rules agree.

Reviewer: haiku-xhigh, run 1

### [NOTE] `review_rounds` shares a name with an existing stats module

`src/squadron/stats/review_rounds.py:47` defines `review_rounds()` for committed round history. The new `pipeline/actions/review_rounds.py` would sit beside it. The packages differ, so nothing clashes, but readers will confuse them. Consider a name such as `later_round.py`.

Reviewer: haiku-xhigh, run 1

### [NOTE] `earlier_findings` has no size bound, unlike the PR block it is said to mirror

`_pr_block` requires a caller-resolved byte cap and refuses to invent one (review/builders/code.py:130-141). The design says the earlier-findings block is rendered "as `_pr_block` does" but gives no cap. Carried findings accumulate across rounds, and their text is model-written. Name the cap (for example `review.max_file_size_bytes`) or state that none applies.

Reviewer: haiku-xhigh, run 1

### [NOTE] Count-0 hunks need an explicit rule

In `git diff -U0`, a pure deletion `+N,0` means "after line N", so the new-side start is the line before the deletion. D1 says the hunk counts "as the two lines around the deletion point", and test line 418 expects 50 and 51 for `+50,0`. That mapping is right for git, but the design does not state it, and an implementer could read the start as the first line. State it, and keep the real-git fixture the design already requires (line 355).

Reviewer: haiku-xhigh, run 1

### [NOTE] The ANSWERS.yaml path is ambiguous

Line 271 puts the RESULTS.md section under `20261122-martian/` and then says "ANSWERS.yaml gains an answer". The file is `project-documents/user/reference/review-recall-results/ANSWERS.yaml`, one level up, and there is none in the martian folder.

Reviewer: haiku-xhigh, run 1

### [NOTE] D9 needs inputs that exist only on this machine

The 50 sandboxes and the harness checkout exist under `~/.config/squadron/martian-20261122/` on this machine, and the design says so (line 80). Walkthrough step 7 and success criterion 350 cannot be met elsewhere. Say who runs D9 and where its output is recorded if the implementer is not on this machine.

Reviewer: haiku-xhigh, run 1

### [NOTE] D3 widens change 1 beyond the pipelines plan entry 47 names

Plan entry 47 says the slice "brings the four to the shipped code review loops (`P6`, `P56`, `P456`)" (900-slices line 522). It also asks the design to decide what `sq review code` outside a loop does with pre-existing findings. D3 answers that: every code review with a diff gets change 1, including `implement`, `implement-plan` and `fix-reviewed` (line 66). That answers the plan's question, but it widens a gating change to commands the plan did not name, and the Technical Scope "Included" list (lines 54-61) does not mention it. List it there or narrow it.

Reviewer: haiku-xhigh, run 1

### [NOTE] The open check's inputs are not defined for the new findings

`verify_outcomes` and `judge_residue_core` take `FindingRecord` lists. `read_findings` takes an `ActionResult` (review/addressed/models.py:153), but the new review's findings are `StructuredFinding` dicts. The design does not say how new findings become records, or whether `fresh_findings` holds only gating findings after the exact-match repeats are dropped (line 218). The moved-to-successor row (line 226) depends on that choice.

Reviewer: haiku-xhigh, run 1

### [NOTE] The verdict rule must not overwrite the existing `stated_verdict`, and must run before the recipe save

The existing rule raises a verdict to the worst finding and records `stated_verdict` (src/squadron/review/parsers.py:1082-1097). Recipe merge sets `DERIVED` (src/squadron/recipes/recipe_merge.py:294). Line 172 says `stated_verdict` "keeps the reviewer's" but not how it treats a value already set. `move_outside` must run before `_enforce_verdict` (review.py:670) and before the recipe's `save` (review.py:691-693), or the saved file shows the old verdict.

Reviewer: haiku-xhigh, run 2

### [NOTE] D1's "not in the diff" set must be the unfiltered one

Line 150 says changed ranges come from `git diff -U0` with no exclude patterns, so a changed `.yaml` is not pre-existing. The second bullet ("not in the diff") needs the same unfiltered set. The existing `_changed_paths` applies exclude patterns (src/squadron/review/git_utils.py:551-564), and `_check_diff_membership` uses the review's own diff files (src/squadron/review/parsers.py:320-346). Name the set.

Reviewer: haiku-xhigh, run 2

### [NOTE] `compute_diff_since` measures to the working tree, not to this review's range end

`compute_diff_since(base)` unions `git diff <base>` and `git status` against the working tree (src/squadron/review/addressed/screens.py:86-123). It cannot take this review's end. In the pipeline the end is the working tree (the snapshot), so the two agree. State that, or pass the end explicitly.

Reviewer: haiku-xhigh, run 2

### [NOTE] Interface list names a field and a private helper

`location_verified` is an attribute of `ReviewFinding` (src/squadron/review/models.py:109), not a `review.parsers` symbol (line 85). "The working-tree snapshot" is `_snapshot_working_tree`, a private helper (src/squadron/review/git_utils.py:662). `review/addressed/models.py:21` imports the pipeline under TYPE_CHECKING, so "has none" (line 114) holds only at runtime.

Reviewer: haiku-xhigh, run 2

### [NOTE] `review_range_end` needs a rule for reading the range end

`resolve_slice_diff_range` returns `merge_base..<tree>` for uncommitted work and `merge_base...<branch>` otherwise (src/squadron/review/git_utils.py:750-753). Both forms are valid for `git diff`, so the tree-or-commit distinction is unnecessary. Record the range's right-hand end, resolved with `rev-parse`, and say how a `...` branch name is resolved.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `carried-from:` tag needs the same fusion handling as `conflicts-with:`

Tags fused to prose are split by `_TAG_FUSION_RE` (src/squadron/review/parsers.py:563), and the `conflicts-with` value is stripped from the description (parsers.py:874-878). `carried-from:` needs both. Add a Test Cases line for a fused tag.

Reviewer: haiku-xhigh, run 2

### [NOTE] Finding ids collide between earlier and new findings

`structured_findings` numbers findings by position (`F001`…). The earlier residue and the new findings come from different reviews and share the same numbers. `screen_exact_match`, `verify_outcomes` and the judge prompt all key on id (src/squadron/review/addressed/verification.py:61-63; src/squadron/pipeline/actions/findings_addressed/screens.py:133-161; src/squadron/review/addressed/judge.py:67-76). The gate has the same shape, but D6's successor rule relies on distinct ids. Namespace the earlier ids in the judge input.

Reviewer: haiku-xhigh, run 2

### [NOTE] Installations with a `code.yaml` override do not get the template change

The shipped template can be overridden in `~/.config/squadron/templates/code.yaml` (comment at line 101). D9's paragraph and the `earlier_findings` input will not reach that user, and the design does not say so. `_validate_inputs` does not reject undeclared inputs (src/squadron/pipeline/actions/review.py:511-540), but the design does not say whether the builder renders the block for an override.

Reviewer: haiku-xhigh, run 2

### [NOTE] Changing `judge_residue`'s signature breaks 12 existing call sites

The tests call `judge_residue(_context(), residue=…, fresh_findings=…, diff=…)` (lines 185-485). Adding `action_type` without a default changes that signature. Give it a default, or update the tests, and name the file in the design.

Reviewer: haiku-xhigh, run 2

### [NOTE] Walkthrough step 5 refuses the copy for the wrong reason

`findings-addressed-cycle`'s loop review uses template `slice` (src/squadron/data/pipelines/findings-addressed-cycle.yaml:30-34). The copy is refused by D4's template rule (line 194), not the gate rule (line 196). Use a copy whose loop review is `code` and has a findings-addressed gate.

Reviewer: haiku-xhigh, run 2

### [NOTE] The ANSWERS.yaml path is not given

`ANSWERS.yaml` is at `project-documents/user/reference/review-recall-results/ANSWERS.yaml`, one level above `20261122-martian/`. Give the path in D9 and in criterion 350.

Reviewer: haiku-xhigh, run 2

### [NOTE] `dateUpdated` is after today's date

`dateUpdated: 20261215`; today is 2026-12-14.

Reviewer: haiku-xhigh, run 2

### [NOTE] New code is added to files already past the size guideline

`pipeline/actions/review.py` is over 1,000 lines and `review/persistence.py` is over 800. The general rules ask for about 300 lines per source file. Put the new logic in the new modules, and name only the call sites in the existing files.

Reviewer: haiku-xhigh, run 2

### [NOTE] Test Cases are missing lines for behavior the design decides

Add one line each for: a recipe review with a moved finding (F1); `round_scope` surviving `expand` (C2); a single-model review with all findings moved rendering "No gating findings" (C3); an empty round range making no reviewer call through `ReviewAction` (C4); the judge using the template's model (C1); and a failed `git diff` of the round range.

Reviewer: haiku-xhigh, run 2

### [NOTE] Failure handling for the round range and `review_range_end` is not stated

The design says what happens when `compute_changed_lines` (line 182) or the open check's git calls (line 216) fail. It does not say what happens when the round range cannot be diffed (an earlier end that is gone, or a git error), or when `review_range_end` cannot be resolved when stamped.

Reviewer: haiku-xhigh, run 2

### [PASS] The `round_scope` targets match the loops

P6.yaml:42, P56.yaml:74 and P456.yaml:95 are the only code-loop review steps. None of the three has a `findings-addressed` gate, and only P456's design loop sets `on_not_converging` (P456.yaml:41). The claim "no shipped pipeline has both" (line 198) holds.

Reviewer: haiku-xhigh, run 2

### [PASS] Run state keeps `ActionResult.metadata` across a resume

`pipeline/state.py:672` stores `dataclasses.asdict(ar)`, and `restored_action_results` rebuilds every field (state.py:154-159). `review_range_end` survives a pause.

Reviewer: haiku-xhigh, run 2

### [PASS] The open-check mapping matches the screens, verification and judge code

`FindingStatus` has the four values in the table. `verify_outcomes` downgrades an unsupported `moved` and an `addressed` over an untouched file (src/squadron/review/addressed/verification.py:66-107). `judge_residue_core` catches transport errors and returns `failed` (src/squadron/review/addressed/judge.py:117-132). These match D6 lines 223-232.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 34025 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 183
- Tokens — prompt / cached / cache write / completion / reasoning: 19683127 / 19088061 / 594856 / 321570 / not computed
- Duration: 1499.7 s
- Cost: $2.05
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
