---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 430
  url: https://github.com/ecorkran/squadron/pull/430
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/430
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: addaad0ffd1e158be62f1d308496927de2045283
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/cli/commands/run.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/pipeline/state.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/cli/commands/run_item.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/pipeline/item_resume.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/pipeline/run_document.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/docs/PIPELINES.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/pipeline/resolver.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/pipeline/run_session.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/cli/run_views.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/pipeline/classification.py"
searches:
  - "grep state\\.params|\\.params\\.get\\(|dict\\([a-z_]*\\.params\\)|resume_params|use_model|resume_model|record_resume_model in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src"
  - "grep model_override|model\\b.*=|def handle_flagged_resume|def handle_item_resume|resume_item\\(|_Run\\(|run\\.params in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/pipeline/item_resume.py"
  - "grep handle_flagged_resume|resume_flagged|flagged_resume in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src"
  - "grep state\\.|resume_params|params|model in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/pipeline/run_resume.py"
  - "grep def resolve\\b|cli_override|def __init__ in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/pipeline/resolver.py"
  - "grep has_profile_param|def _extract_model_override|def classify_for_run in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src"
  - "grep model in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/tests/pipeline/test_item_resume_source.py"
  - "grep --model|resume_model|RunState.*field|log_path in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/docs"
  - "grep record_resume_model|use_model|resume_model|use_model|claim\\(.*model in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/tests"
  - "grep model_override in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/pipeline"
  - "grep resume_command|def check_no_paused_run|def find_matching_run in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/pipeline/state.py"
  - "grep _collect_unknown_alias|cli_override|cascade_candidates|UnknownAlias|raise ClassificationError in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/pipeline/classification.py"
  - "grep _run_record_identity|def check_no_paused_run|def print_recovery|resume_command\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/tests/cli/commands/test_run_resume_model.py"
  - "grep resolver\\.resolve|step_model\\s*=|action_model\\s*=|params=\\{\\*\\*|merged_params|params=resolved in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/pipeline"
  - "grep params\\[.model.\\]|params\\.get\\(.model.|\"model\" in |\"model\" not in |resolve_full\\(|resolver\\.resolve\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/pipeline"
  - "grep classify_params|\\{\\*\\* in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/src/squadron/pipeline/classification.py"
  - "grep model in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-430-2ba0728f/tests/pipeline/test_item_resume.py"
turns: 31
promptTokens: 859073
cachedTokens: 753731
cacheWriteTokens: 105320
completionTokens: 16506
durationSeconds: 107.7
costUsd: 0.662802
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "The model a later resume will use is not shown anywhere"
    location: "src/squadron/pipeline/state.py:323"
  - id: F002
    severity: concern
    category: correctness
    summary: "A model that cannot be used can still be saved to the run"
    location: "src/squadron/cli/commands/run.py:1142-1144"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "`--item` and `--flagged` resumes give the resolver only the command-line `--model`"
    location: "src/squadron/pipeline/item_resume.py:225"
  - id: F004
    severity: pass
    category: correctness
    summary: "The kept model is stored apart from `params` and written with the claim"
    location: "src/squadron/pipeline/state.py:337-346"
---

# Review: code — PR #430

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 5 findings | $0.6628 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | src/squadron/cli/commands/run.py:517-518 | No test checks that a batch item's `--model` stays with that item |

## Findings

### [CONCERN] The model a later resume will use is not shown anywhere

After `--resume X --model sonnet`, a plain resume runs on `sonnet`. The places that describe the run still show the original model:
- `sq run --status` prints `state.params` (`src/squadron/cli/run_views.py:74`).
- The run listing copies `state.params` (`src/squadron/pipeline/run_listing.py:182`).
- The "Found a paused run … Resume?" prompt (`src/squadron/cli/commands/run.py:1785`) names no model. A user who types `sq run P6 X` without `--model` can be resumed on a model chosen in an earlier session.

So the output can say `model: haiku` while the next step spends on another model. Show `resume_model` in the status panel and the listing when it is set.

Reviewer: sonnet-high

### [CONCERN] A model that cannot be used can still be saved to the run

The comment here says a model that cannot be resolved should not stay with the run. Two cases break that:

1. **Empty value in prompt-only mode.** With `--prompt-only --next --model ""` (for example from an unset `"$MODEL"`):
   - `resume_params("")` treats the empty string as absent, so rendering succeeds.
   - `model_override is not None` is true, so `""` is saved.
   - On later resumes, `resume_params()` sees a non-`None` `resume_model` and sets `params["model"] = ""`. A `"{model}"` step then gets an empty model instead of the run's model.
2. **Plain resume of a prompt-only-mode run** (`src/squadron/cli/commands/run.py:1728-1739`). This branch calls `_run_pipeline` directly, without the classification step that `_run_pipeline_sdk` runs first. The claim records the model before any step resolves it, so a typo stays with the run.

Both can be undone by passing a good `--model`. To prevent them, reject an empty `--model` at the CLI boundary, and resolve the model before the claim saves it.

Reviewer: sonnet-high

### [NOTE] `--item` and `--flagged` resumes give the resolver only the command-line `--model`

The kept model now reaches `params["model"]` here. However, `src/squadron/cli/commands/run_item.py:151` still passes `model_override=model`, which is `None` when no `--model` is typed. A plain resume passes the kept model as the override.

Dispatch and review steps still use the kept model, because `executor.py:1219` merges the run params into each action's params. The difference shows up in code that reads only the resolver override:
- pre-run classification
- the findings-addressed judge when it has no model of its own (`actions/findings_addressed/judge.py:61`)

Passing `model_override` from the item's params in `run_body` would make the two resume kinds agree.

Reviewer: sonnet-high

### [PASS] The kept model is stored apart from `params` and written with the claim

- `resume_params()` returns a copy, so `find_matching_run()` still compares against the params the run was started with.
- Older run files load with `resume_model = None`.
- On the SDK path the model is saved in the same locked write as the ownership claim.
- The background test now asserts the model ids actually requested, across a resume with `--model` and a plain resume after it. This is much stronger than counting requests.

Reviewer: sonnet-high

### Run Digest

- Response length: 3717 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 31
- Tokens — prompt / cached / cache write / completion / reasoning: 859073 / 753731 / 105320 / 16506 / not computed
- Duration: 107.7 s
- Cost: $0.66
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
