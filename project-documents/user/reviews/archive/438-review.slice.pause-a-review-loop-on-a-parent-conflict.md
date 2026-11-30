---
docType: review
layer: project
reviewType: slice
slice: pause-a-review-loop-on-a-parent-conflict
targetKind: slice
rulesSource: project
projectRules: []
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: 546d9f3e114184e8e7e1648184153267fa537e43
reviewedBlob: d396ef3239ded77b0833ae2963b0c6ed505fbcdc
reviewedBlobCurrent: true
injected:
  - key: input
    path: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md"
    chars: 22503
    sha256: 34e066d6e03e7c98530c2fd7f886155577779e1ebc1a531edd4adfc82b10c2fd
    whole: true
  - key: against
    path: "project-documents/user/architecture/420-arch.model-benchmark.md"
    chars: 34802
    sha256: 31e1849d02a863dad0500a87c186666bb72e0652a066a084106f1997087f9407
    whole: true
filesRead:
  - "src/squadron/pipeline/run_outcome.py"
  - "/Users/manta/source/repos/manta/amoeba/src/amoeba/operations/pause_observed.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/control_params.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/loop_resolve.py"
  - "src/squadron/pipeline/loop_config.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/review/models.py"
  - "src/squadron/recipes/dedupe.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "tests/pipeline/test_builtin_pipelines.py"
  - "src/squadron/data/pipelines/P4.yaml"
  - "src/squadron/data/templates/slice.yaml"
  - "src/squadron/review/review_client.py"
  - "src/squadron/review/templates/__init__.py"
  - "/Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron/checkpoint_kind.py"
  - "tests/recipes/test_dedupe_parity.py"
  - "src/squadron/metrology/recall_run_models.py"
  - "tests/pipeline/actions/test_review_action_single_file.py"
  - "tests/pipeline/test_summary_context.py"
  - "src/squadron/replay/outcome.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/steps/review.py"
  - "src/squadron/data/pipelines/P45.yaml"
  - "src/squadron/data/pipelines/P456.yaml"
  - "src/squadron/benchmark/pause_answer.py"
  - "src/squadron/benchmark/replay_one.py"
  - "src/squadron/benchmark/replay_outcome.py"
searches:
  - "list_files src/squadron/{data/templates/slice.yaml,review/{parsers,models,persistence}.py,recipes/*.py,pipeline/{loop_config,control_params,executor,state,run_outcome,parent_conflict}.py,pipeline/steps/loop.py,pipeline/actions/{dispatch,review}.py,cli/commands/run.py} in ."
  - "grep RESUMED_FROM_HANDOFF|OVERRIDE_INSTRUCTIONS|_findings_block|_run_loop_rounds|NO_INVENTED_GATES_CRITERION|class CheckpointKind|def checkpoint_document in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/{pause_observed,checkpoint_kind}.py in /Users/manta/source/repos/manta"
  - "list_files project-documents/user/slices/{434,435,432,437,951}-*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/recipes/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/{pipeline/parent_conflict.py,data/templates/slice.yaml,pipeline/loop_config.py,pipeline/steps/loop.py,pipeline/state.py,review/models.py,review/parsers.py,review/persistence.py,pipeline/actions/review.py,cli/commands/run.py} in /Users/manta/source/repos/manta/squadron"
  - "grep ^\\s*- (loop|review|dispatch|gate|checkpoint|commit|each|step|resolve):|on_exhaust|feedback|template:|max:|until:|name:|steps:|recipe|model: in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/P4.yaml"
  - "grep on_exhaust|loop:|feedback|template: slice|template: tasks|template: design|recipe in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep def _loop_exhaust_result|def _loop_skip_result|def _loop_accept_decision_result|def _degenerate_start_iteration_result|def _resume_start_iteration|def _loop_failure_status in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep start_from_iteration|resumed_handoff|resume_accept|def final_review|def last_with_verdict|class StepState|class RecordedCheckpoint|checkpoint:|class CheckpointRecord|paused_at in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep iteration=|prior_round_results=|exhausted=|accepted= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep CheckpointKind|agent_question|AGENT_QUESTION|Answer with|OVERRIDE_INSTRUCTIONS|ACCEPT_DECISION|def _print_pause|def _print_checkpoint|checkpoint\\[|kind ==|\"kind\"|on.pause|on_pause in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep params=|state\\.params|\\.params\\b.*=|def resume_iteration_for|def claim in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep class ReviewFinding|class StructuredFinding|class Verdict|location|category|severity|def |conflict in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep location|category|severity|def |conflict|_LABEL|_KEYS|re\\.compile|key in /Users/manta/source/repos/manta/squadron/src/squadron/review/parsers.py"
  - "grep location|category|severity|def |finding|camel|dict|yaml in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep findings|to_dict|structured_findings|review_file|REVIEW_FILE in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep --strict|def validate|on_exhaust|skip_if_met|known keys|_LOOP_KEYS|KNOWN in /Users/manta/source/repos/manta/squadron/src"
  - "grep CheckpointKind|RESERVED_PARAMS|reserved_param_error|_KNOWN_KEYS|known_keys|StructuredFinding\\(|ReviewFinding\\(|structured_findings|\"findings\"|on_exhaust in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/**/{test_executor_loop_body,test_resume_paused_loop_contract,test_run_outcome,test_loop_config,test_parsers,test_persistence,test_dedupe,test_recipe_merge}*.py in /Users/manta/source/repos/manta/squadron"
  - "grep --strict in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep known_keys|_KNOWN_KEYS|frozenset|== \\{|set\\(.*\\) ==|sorted\\(|CheckpointKind|checkpoint\\)?\\s*==|\"question\"|RESERVED in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep replace\\(|merge_group|conflict|description|== \\[|ReviewFinding\\( in /Users/manta/source/repos/manta/squadron/tests/recipes/test_dedupe_parity.py"
  - "grep asdict|__dict__|to_dict\\(\\)\\[|keys\\(\\)|== \\{|assert .*findings.* ==|location:|category: in /Users/manta/source/repos/manta/squadron/tests/review/test_persistence.py"
  - "grep checkpoint|question|kind|== \\{|keys in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_run_outcome.py"
  - "grep loop|known in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_known_keys.py"
  - "grep ^status:|D9|cost bound|max_cost|print.*bound|bound in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/434-slice.recipe-reviews-in-pipelines.md"
  - "grep ^status:|dateUpdated in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md"
  - "grep def run\\(|def resume|slice|pipeline_args|positional|argument\\(|\"--json\"|\"--instructions\"|\"--decision\"|\"--strict\"|\"--resume\"|typer.Argument|\\bparams\\b.*Argument in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def review_slice|@review_app.command|command\\(\\\"slice\\\"|\\\"slice\\\"|\"-v\"|--model in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "list_files docs/{PIPELINES.md,COMMANDS.md} in /Users/manta/source/repos/manta/squadron"
  - "grep \"--json\"|def list_runs|command\\(\"list\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep def handle_pause|UnknownKind|OTHER_CHECKPOINT|def parse_checkpoint_kind in /Users/manta/source/repos/manta/amoeba/src"
  - "grep rules|CLAUDE\\.md|AGENTS\\.md|Project rules|rules_block|project_rules in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep load_rules_content|RULES_SEPARATOR|rules_text|rules_block|def render_rules|rules_content|NO_INVENTED_GATES_CRITERION|system_prompt \\+=|system_prompt = in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep RULES_SEPARATOR|def |name|path|heading|# in /Users/manta/source/repos/manta/squadron/src/squadron/project_rules/render.py"
  - "grep config/squadron/templates|USER_TEMPLATE|user_templates|def load_template|def resolve_template|def find_template|data_dir\\(\\)|templates_dir in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep RESERVED_PARAMS|reserved_param_error|RESUMED_FROM_HANDOFF|first_unfinished_step_of in /Users/manta/source/repos/manta/squadron"
  - "grep CheckpointKind|known_keys|_KNOWN_KEYS|LOOP_EXHAUSTED|\"loop_exhausted\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep upstream|checkpoint_kind|sync|mirror in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep later|correct|counted|no later|ground.truth|corrected in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/432-slice.document-review-recall-from-real-corrections.md"
  - "list_files project-documents/user/slices/183-*.md in /Users/manta/source/repos/manta/squadron"
  - "grep def slice_review_stem|return f\"\\{index\\}-review|review\\.\\{review_type\\}|-review\\. in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep 183[^0-9].*(drop|Dropped|dropped)|(drop|dropped).*\\b183\\b|slice 183 in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep def prompt_identity|prompt_identity\\s*=|promptIdentity|prompt_hash|template_hash|def template_identity|prompt_version in /Users/manta/source/repos/manta/squadron/src"
  - "grep \"raw_category\"|\"location_verified\"|model_dump\\(|\"prior_round_results\"|\"loop_commits\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep findings == \\[|findings\\) == \\[|structured_findings == \\[|\"summary\": \" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep PAUSED|paused|pause|exhausted|checkpoint in /Users/manta/source/repos/manta/squadron/src/squadron/replay"
  - "list_files src/squadron/**/{loop_config,loop,executor,models,parsers,persistence,dedupe,recipe_merge,run_outcome,state,control_params,dispatch,review,run,parent_conflict}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{slice.yaml,P4.yaml,P45.yaml,P456.yaml} in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/{pause_observed.py,checkpoint_kind.py} in /Users/manta/source/repos/manta"
  - "grep on_parent_conflict|conflicts_with|conflictsWith|conflicts-with|PARENT_CONFLICT|parent_conflict in /Users/manta/source/repos/manta/squadron"
  - "grep def |RESUMED_FROM_HANDOFF|ACCEPT_DECISION|OVERRIDE_INSTRUCTIONS|exhausted|ExhaustBehavior|PAUSED in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep start_from_iteration|resume_iteration_for|OVERRIDE_INSTRUCTIONS|instructions in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep OVERRIDE_INSTRUCTIONS|override_instructions|def _findings_block|RESUMED_FROM_HANDOFF|ACCEPT_DECISION|checkpoint_document|\\bfindings\\b.*= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep agent_question|AGENT_QUESTION|Answer with|on_pause|on-pause|checkpoint_kind|CheckpointKind|loop_exhausted|LOOP_EXHAUSTED|UNKNOWN|handle_pause in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep NO_INVENTED_GATES_CRITERION|on_exhaust|revision_number|feedback in /Users/manta/source/repos/manta/squadron/src"
  - "grep PAUSED|paused|checkpoint|def |template|prompt_identity|identity in /Users/manta/source/repos/manta/squadron/src/squadron/replay/outcome.py"
  - "grep def |rules|template|sha|hash in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/prompt_identity.py"
  - "grep rules_content|def build|def run_review|prompt_template|user_prompt|build_user_prompt|build_prompt in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep STANDING_PAUSE_ANSWER|MAX_PAUSES_ANSWERED|PAUSED|paused|--resume in /Users/manta/source/repos/manta/squadron/src"
  - "grep amoeba|handle_pause|agent_question|UnknownKind in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/pause_observed.py"
  - "grep structured_findings|location_verified|raw_category|def _finding|findings:|severity|category in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep def parse_findings|unknown|extra|KNOWN|raw_category|rawCategory|location in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep NO_INVENTED_GATES_CRITERION|_execute_loop_step\\(|_execute_loop_body\\(|_run_loop_rounds\\( in /Users/manta/source/repos/manta/squadron"
  - "grep CheckpointKind|PARENT|known_keys|_KNOWN_KEYS|RESERVED_PARAMS|structured_findings|StructuredFinding\\(|\\.__dict__|asdict\\(|on_exhaust|slice\\.yaml|tool_exclude|template_text|system_prompt ==|sha256 in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/{pipeline/test_executor_loop_body.py,pipeline/test_resume_paused_loop_contract.py,pipeline/test_run_outcome.py,review/test_no_invented_gates.py,recipes/test_dedupe.py,recipes/test_recipe_merge.py} in /Users/manta/source/repos/manta/squadron"
  - "grep CheckpointKind|set\\(.*known_keys|known_keys ==|_KNOWN_KEYS|frozenset\\(\\{\"max\"|\"on_exhaust\"|rawCategory|raw_category|to_dict\\(\\)\\)|structured_findings|location_verified|== \\{|sorted\\(.*keys|len\\(.*findings|fields\\(StructuredFinding|fields\\(ReviewFinding|RESERVED_PARAMS in /Users/manta/source/repos/manta/squadron/tests"
  - "grep loop in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep EXECUTOR_STEP_KEYS|def validate_loop|loop_dict|known_keys in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep CheckpointKind|loop_exhausted|LOOP_EXHAUSTED|AGENT_QUESTION|members|_KNOWN|known_keys|== \\{\"max\"|\"on_exhaust\" in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep frontmatter|startswith\\(|\\.splitlines\\(\\)|== \\[|== \"|assert .*lines|findings: in /Users/manta/source/repos/manta/squadron/tests/review/test_persistence.py"
  - "grep def merged_findings|def _finding|StructuredFinding|ReviewFinding|severity|dedupe|location|category|findings= in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_merge.py"
  - "grep 438|parent.conflict|pause|conflict in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep existing|skip|def _expand_phase|keep in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/phase.py"
  - "grep @\\w+\\.command\\(|def slice|def review_slice|\"--model\"|\"-v\"|--verbose|def runs_list|\"--json\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def phase_accepted|def loop_rounds|def phase_verdict in /Users/manta/source/repos/manta/squadron/src/squadron/stats/producer_units.py"
  - "grep command\\(\"slice\"|command\\(\\\"slice|review_app\\.command|\"-v\"|--model in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep def _pipeline_params|positional|first_param|required param|\"slice\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep prompt_hash|promptHash|prompt_identity|system_prompt_sha|template_sha|template_hash|template_version in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/user/slices/{432,434,437,951,183}*.md in /Users/manta/source/repos/manta/squadron"
  - "grep 183[-.\\s].*(drop|Dropped)|dropped.*183|\\b183\\b.*drop in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep prompt_hash|promptHash|prompt_identity|template_sha|template_hash|prompt: in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/recipe_review_models.py"
  - "grep \\b183\\b in /Users/manta/source/repos/manta/squadron/project-documents/user/project-guides"
  - "grep template_hash\\s*=|def .*template_hash|sha256.*template|template.*sha256 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \\b183\\b.*(slice|drop|Drop)|(slice|Slice) 183|183-slice|183- in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "grep def handle_pause|def classify_run_only|handle_pause\\( in /Users/manta/source/repos/manta/amoeba/src"
turns: 165
promptTokens: 12214263
cachedTokens: 11645310
cacheWriteTokens: 568809
completionTokens: 293506
durationSeconds: 1309.0
costUsd: 1.620986
squadronVersion: 0.24.40
findings:
  - id: F001
    severity: fail
    category: architecture
    summary: "Production loop, resume and CLI changes exceed 420's review-path limit"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:68-81"
  - id: F002
    severity: fail
    category: state
    summary: "The pause does not define its round or its review, and both readings break"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:94"
  - id: F003
    severity: concern
    category: state
    summary: "The skip flag would disable the check for the whole resumed invocation"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:154"
  - id: F004
    severity: concern
    category: integration
    summary: "The check's input is not specified: which review, and which severity form"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:87"
  - id: F005
    severity: concern
    category: integration
    summary: "The D11 merge leaks a CONCERN's tag and misses a later FAIL member's tag"
    location: "src/squadron/recipes/dedupe.py:143"
  - id: F006
    severity: concern
    category: integration
    summary: "Tag parsing: fusion and body stripping are not covered"
    location: "src/squadron/review/parsers.py:559"
  - id: F007
    severity: concern
    category: error-handling
    summary: "The file check lacks failure modes, and its location is stated two ways"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:122"
  - id: F008
    severity: concern
    category: design-consistency
    summary: "A resume with no instructions lets the writer settle the conflict"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:157"
  - id: F009
    severity: concern
    category: state
    summary: "A killed resumed round: recovery and ruling durability are not stated"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:160"
  - id: F010
    severity: concern
    category: integration
    summary: "The CLI has no path to the question, and the expected output differs from the component row"
    location: "src/squadron/cli/commands/run.py:783-787"
  - id: F011
    severity: concern
    category: integration
    summary: "The review-prompt seam is named wrongly and missing from the component table"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:165"
  - id: F012
    severity: concern
    category: testing
    summary: "An existing test pins the full finding dict, and the design does not list it"
    location: "tests/pipeline/actions/test_review_action_single_file.py:120"
  - id: F013
    severity: concern
    category: integration
    summary: "A replayed P4 that pauses is classed as a configuration failure"
    location: "src/squadron/replay/outcome.py:126-134"
  - id: F014
    severity: concern
    category: error-handling
    summary: "A user's own slice template silently turns the tag off"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:70"
  - id: F015
    severity: concern
    category: testing
    summary: "The four-design check runs single-model review, not the first-review recipe"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:258"
  - id: F016
    severity: concern
    category: accuracy
    summary: "The labelled \"known conflicts\" hold only at historical commits, and D2 rests on them"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:110"
  - id: F017
    severity: concern
    category: integration
    summary: "Amoeba's \"earlier rulings\" are not stored anywhere"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:224"
  - id: F018
    severity: concern
    category: proportionality
    summary: "Proportionality: cut three pieces"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:72"
  - id: F019
    severity: fail
    category: scope
    summary: "D9 sends the ruling to reviews the design and the plan exclude"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:162-167"
  - id: F020
    severity: concern
    category: under-specification
    summary: "The loop key is silently ignored on sub-field loops"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:74-76"
  - id: F021
    severity: concern
    category: integration
    summary: "Walk-through step 2 cannot reproduce the reviewed design"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:272-278"
  - id: F022
    severity: concern
    category: integration
    summary: "Recipe review records carry a template hash that the template edit changes"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:322-324"
  - id: F023
    severity: concern
    category: scope
    summary: "D1's spelling variants add cases the slice does not have"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:101"
  - id: F024
    severity: note
    category: dependencies
    summary: "435 is listed as built and on main, but its doc says not started"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:54"
  - id: F025
    severity: note
    category: integration
    summary: "The template change moves each reviewer's config key, which 420's comparability rule covers"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:324"
  - id: F026
    severity: note
    category: accuracy
    summary: "Two claims rest on material outside the repository"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:19"
  - id: F027
    severity: pass
    category: integration
    summary: "Amoeba's handling of an unknown kind matches the design"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:149"
  - id: F028
    severity: pass
    category: integration
    summary: "The walkthrough's commands and review-file name exist"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:266"
  - id: F029
    severity: note
    category: under-specification
    summary: "The checkpoint-kind position is stated inaccurately"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:145"
  - id: F030
    severity: note
    category: scope
    summary: "Integration Points says Amoeba can answer from \"earlier rulings\", which D10 excludes"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:224"
  - id: F031
    severity: note
    category: under-specification
    summary: "The new control param and its detector are unnamed"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:154"
  - id: F032
    severity: note
    category: scope
    summary: "Two history claims cannot be checked from this repository"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:138"
---

# Review: slice — slice 438

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $0.7757 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.8400 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 34 → 23 findings | $0.0053 |

## Findings

### [FAIL] Production loop, resume and CLI changes exceed 420's review-path limit

420's 20261118 amendment says the component changes production behaviour in one place, "limited to the review path: the review action and its pre-run check, `sq review`, and the review file's frontmatter" (`project-documents/user/architecture/420-arch.model-benchmark.md:40`). The 20261129 amendment widens that for 435 and says its production change "stays on the review path" (420 line 60). This design is outside both. It changes the loop executor (`_run_loop_rounds`), the loop keys, run state and run outcome, the revise dispatch prompt, the resume params and the CLI, and it adds a pause kind to three pipelines. None of that is on the review path, and no amendment names it. Either 420 gets an amendment that names these changes, as 435's did, or 438 is re-scoped to the review path. The parent chain (frontmatter line 5) makes 420's limit binding.

Also raised in run 2: "The change lands outside the review path that 420 allows for production behaviour" (project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:68-81)

Reviewer: haiku-xhigh, run 1

### [FAIL] The pause does not define its round or its review, and both readings break

Resume re-enters at the recorded `StepState.iteration` (`src/squadron/pipeline/state.py:752-766`), and loop rounds are restored only when the resume round is above 1 (`src/squadron/pipeline/executor.py:922-923`). Line 94 says the pause records "the round it was raised on", and the example shows `"round": 1` (line 210). It never says which round, or what the paused step's `action_results` hold.
- If the record holds the round to run next (N): `_reviews()` counts rounds back from `iteration` (`src/squadron/pipeline/run_outcome.py:83-90`), so for any pause before round N ≥ 2 every review is labelled one too high. `checkpoint.review_file` reads the loop step's own `action_results` (`run_outcome.py:190-196`), which are empty for a round-1 pause, because the paused review sits in the earlier `design` step. The 434 example pauses on round 1 (line 270), and the walkthrough expects the review file (line 278).
- If it holds the reviewed round (N−1): resume re-runs round N−1's body. At start 1 no loop rounds are restored, so the revise reads the pre-loop review instead of the one that paused.

Store the resume round separately from the reviewed round's results. Store the review file path in the pause record so `checkpoint_document` does not depend on `action_results`. `checkpoint_document` also takes `question` from action metadata today (`run_outcome.py:142`, `171-177`), so that source changes too.

Also raised in run 2: "The pause's round and review file don't fit the existing StepState fields" (project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:209-217)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The skip flag would disable the check for the whole resumed invocation

D8 says the loop "skips the check for the review it paused on" (line 154), and line 160 says a later review "can pause again". The pattern the design copies sets a param for the restarted step (`executor.py:713-714`), pops it after the step (`executor.py:746`), and `_run_loop_rounds` reads `merged_params` in every round. A flag set that way skips every round's check in that invocation, so no later review in the resume can pause. The skip must be consumed on the first round only (`iteration == start_iteration`). The key also needs an entry in `RESERVED_PARAMS` (`src/squadron/pipeline/control_params.py:32-40`), which the loader enforces (`src/squadron/pipeline/loader.py:387`). The design names the pattern but not that registry.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The check's input is not specified: which review, and which severity form

Step 3 says the check takes "the review that round would revise from" but not how to find it. `feedback: review` takes the latest review in scope by scanning `prior_outputs` in reverse (`src/squadron/pipeline/actions/dispatch.py:922-929`). The check must pick the same review, or it checks one the revise does not read. The findings it reads are dicts built from `StructuredFinding.__dict__` (`src/squadron/pipeline/actions/review.py:862`), and their severity is lowercase (`src/squadron/review/models.py:519`, `f.severity.value.lower()`). D4 says "its severity is FAIL" (line 122). A comparison against `"FAIL"` never matches, so the loop never pauses.

Also raised in run 2: "D4's "severity is FAIL" doesn't match the data the loop reads" (project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:119-122)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The D11 merge leaks a CONCERN's tag and misses a later FAIL member's tag

`merge_group` returns `replace(kept, description=…)`, where `kept` is the representative (`dedupe.py:136-137`). `replace` copies the representative's own `conflicts_with`, and D11 forbids that in two cases. A group with no FAIL member whose representative is a tagged CONCERN gets the tag, which line 183 rejects. A group whose representative is an untagged FAIL, with a later FAIL member tagged, gets no tag, so the merged finding misses a pause that the tagged member alone would have caused (line 181). Set `conflicts_with` explicitly from the rule. Also, D11 orders members by "recipe order, then repeat number" (line 179), but `representative` ranks by severity, then repeat, then index within the run (`dedupe.py:117-122`). Name the order the rule uses.

Also raised in run 2: "D11's ordering and copy rule don't match the merge code" (project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:179-183)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Tag parsing: fusion and body stripping are not covered

D1 says the tag is parsed "the way `location:` and `category:` are" (line 101). Those two depend on three things the design does not list. The first is the `^…$` MULTILINE regexes (`parsers.py:116-117`). The second is the fusion normalizer, which splits a tag fused to a title or prose. `_TAG_FUSION_RE` (line 559) handles only `category:|location:`. The third is body stripping after extraction (lines 837-849), so the tag does not stay in the finding text. Without the fusion entry, a fused tag is silently not parsed and the pause never fires. Each accepted spelling in line 101 (`conflicts-with:`, `conflicts_with:`, `Conflicts with:`) needs its own pattern.

Also raised in run 2: "The tag is lost in newline-free responses, and "parsed the way location: is" is not accurate" (project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:101)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The file check lacks failure modes, and its location is stated two ways

D4 requires "a file under the project root" (line 122). The component row says "a file-exists check" (line 75), and `Path.exists()` is true for a directory. So `conflicts-with: project-documents/user/architecture` would pause with a question about a directory. The design does not say how it treats `..`, absolute paths or symlinks out of the root, or what happens on a permission error. Line 124 puts the check in the loop, and line 75 puts it in `parent_conflict.py`. Specify `is_file()` on the resolved path under the root, the outcome for each rejection (the WARNING and ordinary-finding path on line 122), and one location for the check.

Also raised in run 2: "A file-exists check built on the existing resolver would accept any same-named file" (project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:122)

Reviewer: haiku-xhigh, run 1

### [CONCERN] A resume with no instructions lets the writer settle the conflict

The Overview says the writer cannot settle a parent conflict, because settling it "means either giving up the decision or changing the parent" (line 17). D8 says a resume with no instructions "runs the round as it does today" (line 157). Today's round turns the FAIL finding into a revision, which is the writer deciding. Pick one of three: refuse a parent-conflict resume without `--instructions`, re-pause, or tell the writer to leave the departure as written and mark it unresolved. The current text does not fit the Overview.

Also raised in run 2: "A kill or a no-instructions resume can lose the ruling or re-raise the conflict" (project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:155-160, 169-174)

Reviewer: haiku-xhigh, run 1

### [CONCERN] A killed resumed round: recovery and ruling durability are not stated

"No command leaves the run paused on the same review" (line 160) covers commands, not a kill. A kill during the resumed revise leaves the pause record as it was, because the step writes no new record until it returns. The next resume is again a parent-conflict resume, so it skips the check. The writer's partial edits stay uncommitted in the working tree. A ruling the writer recorded is in the document, but the instructions are gone unless the user re-supplies them. Name the recovery: re-run `sq run --resume` with the instructions, and the revise runs over its partial edits. Also say whether the ruling is durable only when the writer recorded it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The CLI has no path to the question, and the expected output differs from the component row

`_display_recovery` prints a question only when an action's metadata carries `AGENT_QUESTION_KEY` (`run.py:783`, `798-805`). A parent-conflict question lives in the step's pause record, which the `PipelineResult` the CLI receives does not carry. The component row (line 80) says the CLI prints the question and the resume command. The walkthrough (line 278) also expects the review file, which neither the row nor D7 names. Specify how the question and review file reach `PipelineResult`, either as a field on `StepResult` or by re-reading state, and specify the printed lines for this kind.

Also raised in run 2: "The question has no path from the executor to `sq run`" (project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:80, 88)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The review-prompt seam is named wrongly and missing from the component table

D9 puts the ruling "after the rules block" in "its prompt" (line 165). Review rules go into the system prompt under "## Additional Review Rules" (`src/squadron/review/review_client.py:145-146`), assembled in `assemble_system_prompt` (lines 134-148, called at line 228). The component row (line 79) names only `pipeline/actions/review.py`, and that file does not read `OVERRIDE_INSTRUCTIONS` today. Only `run.py`, `executor.py`, `dispatch.py` and `item_resume.py` do. Name the function that takes the instructions and the prompt they land in, and add it to Interfaces Required.

Also raised in run 2: "The rules-block path and the review-file record are missing from the design" (project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:79, 165-167, 216-217)

Reviewer: haiku-xhigh, run 1

### [CONCERN] An existing test pins the full finding dict, and the design does not list it

`result.findings == [{...}]` compares the whole `StructuredFinding.__dict__`, which `src/squadron/pipeline/actions/review.py:862` puts into every finding. Adding `conflicts_with` to `StructuredFinding` adds a key to each finding and fails this assertion. The test's own comment (lines 128-129) records the slice-402 precedent: the pin was updated when a key was added. The design's list of tests that must pass (line 252) names only the three loop tests. Add this test to the update list, or leave `conflicts_with` out of the dict when it is `None`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A replayed P4 that pauses is classed as a configuration failure

420 says `sq replay` runs P4 or P5 as an `sq run` subprocess (`420-arch.model-benchmark.md:106`), and that a failure the config did not cause must not count against it ("Absent is not zero", 420 line 98). `_decide` returns EXHAUSTED only for `loop.exhausted and not loop.accepted` (`outcome.py:127`). A parent-conflict pause before a round has `exhausted` false, so it reaches the `phase_accepted` check and then FAILED with `FailureClass.OTHER` (lines 131-134), unless `phase_accepted` says otherwise. The design does not mention replays. Add an outcome for `parent_conflict` that the case rules treat as harness-side, or keep the key off in replay runs.

Also raised in run 2: "A replayed design that pauses is recorded as a failed run" (project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md#Integration Points)

Reviewer: haiku-xhigh, run 1

### [CONCERN] A user's own slice template silently turns the tag off

User templates in `~/.config/squadron/templates/` replace built-in templates of the same name (`src/squadron/review/templates/__init__.py:280-285`). Anyone who has copied `slice.yaml` never gets the tag instruction. The reviewer never tags, the loop never pauses, and nothing reports it. Add a WARNING when a loop sets `on_parent_conflict` and the review template in use has no tag text, or name the override case in `docs/PIPELINES.md`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The four-design check runs single-model review, not the first-review recipe

The check runs the designs with `haiku-xhigh` (line 258, and walkthrough line 266). P4's first review is the recipe `haiku-xhigh-x2` (`src/squadron/data/pipelines/P4.yaml:11`, `:20`), and that path runs the recipe merge and the D11 dedupe. So the check does not test the path that produces tags in production. Run it through the recipe, or state that it covers only single-model reviews.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The labelled "known conflicts" hold only at historical commits, and D2 rests on them

Line 110 says both labelled cases are contradictions. At HEAD, 434's D9 describes a production recipe review. 420's 20261118 amendment says such a review "is not a measured run. It prints no bound of its own" (`420-arch.model-benchmark.md:43`), which line 21 does not mention. 432's D1 excludes "a flaw with no correcting commit" (`project-documents/user/slices/432-slice.document-review-recall-from-real-corrections.md:155`), where line 22 says the design counts them. Both were conflicts at their first-review commits, which is what line 258 checks. State the commit and the arch version each example is judged against, and drop "in this repository" (line 19) if the cases are historical.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Amoeba's "earlier rulings" are not stored anywhere

D10 rejects a rulings store and says a later invocation is not told (lines 172-174). Line 224 says Amoeba can answer "from a project's rules and earlier rulings". Squadron records no ruling for Amoeba to read, except in the document. Delete "and earlier rulings", or name where Amoeba would read them.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Proportionality: cut three pieces

- The `recipes/recipe_merge.py` row (line 72) changes nothing. `_marked` uses `dataclasses.replace` (`src/squadron/recipes/recipe_merge.py:61-65`), so the field already survives. Keep a test and drop the row.
- D9's general rule (line 167) and its exhausted-loop example go past the conflict case. The conflict needs only the ruling given to the reviews after a parent-conflict resume. Defer the general form.
- The Amoeba bullet (line 224) is the earlier-rulings problem above. Drop it with that fix.

Reviewer: haiku-xhigh, run 1

### [FAIL] D9 sends the ruling to reviews the design and the plan exclude

D9 applies the ruling to "every review run under `--instructions`, not only after a parent_conflict pause" (line 167). The code makes that reach further than the loop. `--instructions` is written into the run's params (`cli/commands/run.py:318-320`). `execute_pipeline` pops only `RESUMED_FROM_HANDOFF` and `ACCEPT_DECISION` at step end (`src/squadron/pipeline/executor.py:746-748`). `_apply_override` prepends the instruction to every dispatch prompt (`src/squadron/pipeline/actions/dispatch.py:996-1006`). So the ruling reaches the tasks loop's dispatches and reviews in P45 (`P45.yaml:36-52`), and the implement dispatch and code-review loop in P456 (`P456.yaml:71-91`). That contradicts the plan entry, which requires "Loops without the key, code review loops and the batch pipelines are unchanged" (project-documents/user/architecture/420-slices.model-benchmark.md:230). It also contradicts the design's own exclusions (lines 43-44) and its success criterion that a loop without the key gives the same result as before (line 246). Fix: scope the ruling to the paused loop's document reviews and clear it when that loop finishes.

Also raised in run 1: "D9 widens every `--instructions` resume, and "in scope" means the whole invocation" (project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:167)

Reviewer: haiku-xhigh, run 2

### [CONCERN] The loop key is silently ignored on sub-field loops

`loop:` is accepted as a sub-field of any step (`steps/protocol.py:12`, `loader.py:310-329`) and runs through `_execute_loop_step` (`executor.py:1067-1077`), which has no check. `parse_loop_config` ignores unknown keys (`loop_config.py:102-132`). The design puts validation in `LoopStepType.validate` (line 129), but that method never sees sub-field loops. So `on_parent_conflict: checkpoint` on a sub-field loop passes validation and does nothing. The design should either reject the key on sub-field loops or implement the check in `_execute_loop_step`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Walk-through step 2 cannot reproduce the reviewed design

`sq run P4 434` runs the phase-4 `design` step first. P4 does not set `existing: keep` (`P4.yaml:17-21`), and the design step writes the slice document before its first review. The document reviewed is therefore a new draft, not the first-review commit's design that step 1 reviewed. The `existing: keep` policy exists for design steps (`pipeline/steps/phase.py:221-222`). The walk-through should start the run at the review, or set `existing: keep`, and say which.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Recipe review records carry a template hash that the template edit changes

Each recipe review record keeps `template_hash`, taken from the template the review runs with (`src/squadron/recipes/recipe_review.py:147`; `metrology/recipe_review_models.py:89`). Slices 430, 431 and 433 read those records (420-arch:44). Architecture 420 says a report compares only results whose identities match and flags the rest (420-arch:71). This slice edits the slice template that every slice review uses, including the recipe default 435 set for P4, P45 and P456 (420-arch:60). Special Considerations call the change "a few lines". The design should state that earlier and later recipe records will not share a template hash, and what reports will show.

Reviewer: haiku-xhigh, run 2

### [CONCERN] D1's spelling variants add cases the slice does not have

D1 accepts `conflicts_with:`, `Conflicts with:` and any case. The existing parsers accept one spelling for `category:` and `location:` (`parsers.py:116-117`), and the template names one form. The extra spellings add a regex and a test matrix that nothing produces. Cut to `conflicts-with:`, case-insensitive, and say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] 435 is listed as built and on main, but its doc says not started

The design says 435 "is implemented first" and that everything else is on main (line 54). 435's doc has `status: not_started` (`project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:10`), and its commits are on the current branch. Name the base 438 builds on.

Reviewer: haiku-xhigh, run 1

### [NOTE] The template change moves each reviewer's config key, which 420's comparability rule covers

`config_key` includes `template_hash` (`src/squadron/metrology/recall_run_models.py:95-103`), so recall results from 432 and 430 before and after 438 are flagged as different configs. That meets 420's rule that reports flag what does not match (420 line 71). The design says only that findings are "otherwise unchanged in kind" (line 324). Say that the recall reports will flag the change.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two claims rest on material outside the repository

The "51 FAIL findings from nine loops" and "six were parent conflicts" figures (line 19) come from issue #402, which is not in the repo. "Slice 183, dropped 20261129" (line 138) has no slice doc in `project-documents/user/slices`. Both are unverified here.

Reviewer: haiku-xhigh, run 1

### [PASS] Amoeba's handling of an unknown kind matches the design

`parse_kind` returns `UnknownKind(raw)` for a kind it does not recognize (`amoeba/src/amoeba/upstream/squadron/checkpoint_kind.py:40-55`). `classify_run_only` sends any kind other than `agent_question` to `OTHER_CHECKPOINT` (`amoeba/src/amoeba/operations/pause_observed.py:66-67`), so Amoeba waits, as line 47 says.

Reviewer: haiku-xhigh, run 1

### [PASS] The walkthrough's commands and review-file name exist

`sq review slice <n> --model … -v` (`src/squadron/cli/commands/review.py:1002-1022`), `sq run <pipeline> <target>` (the target binds to the first required param, `run.py:1179-1182`; P4 has `slice: required`), `--decision` and `--instructions` (`run.py:1248-1254`), `--strict` with `--validate` (`run.py:1225-1232`), and `sq runs list --json` (`src/squadron/cli/commands/runs.py:41-52`) all exist. The review filename `{index}-review.{type}.{name}` matches the walkthrough's grep (`src/squadron/review/persistence.py:121`).

Reviewer: haiku-xhigh, run 1

### [NOTE] The checkpoint-kind position is stated inaccurately

The design places the new kind "after usage_limit and agent_question and before loop_exhausted". `_checkpoint_kind` also checks `awaits_human` and `interactive_checkpoint` between those two (`pipeline/run_outcome.py:146-159`). The design should state where the new kind sits relative to them.

Reviewer: haiku-xhigh, run 2

### [NOTE] Integration Points says Amoeba can answer from "earlier rulings", which D10 excludes

D10 says squadron stores no rulings (line 169), and Amoeba answering is excluded (line 47). Line 224 says Amoeba "can answer it from a project's rules and earlier rulings". Earlier rulings would need a store, and the design should either name Amoeba's store or drop the phrase.

Reviewer: haiku-xhigh, run 2

### [NOTE] The new control param and its detector are unnamed

The design asks for a control param set and removed "the way RESUMED_FROM_HANDOFF is set". The new key needs an entry in `RESERVED_PARAMS` (`pipeline/control_params.py:32-40`) so that `-p` cannot set it. The skip flag also needs its own detector, because `_paused_unfinished` recognises only hand-off and usage-limit pauses (`executor.py:941-963`).

Reviewer: haiku-xhigh, run 2

### [NOTE] Two history claims cannot be checked from this repository

The "51 FAIL findings from nine loops" and "six parent conflicts" (lines 19-22) come from #402, which is not in the repository. "Slice 183, dropped 20261129" (line 138): the architecture folder describes slice 183 as the Findings Ledger (`project-documents/user/architecture/180-slices.pipeline-intelligence.md:114`, `:150`), but I found no record of its drop. The claim that all three conflicts came back in the labeled data (line 138) is also unverified. Confirm these before the slice cites them.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 24084 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 165
- Tokens — prompt / cached / cache write / completion / reasoning: 12214263 / 11645310 / 568809 / 293506 / not computed
- Duration: 1309.0 s
- Cost: $1.62
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
