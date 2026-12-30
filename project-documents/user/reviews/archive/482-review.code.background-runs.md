---
docType: review
layer: project
reviewType: code
slice: background-runs
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/482-slice.background-runs.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: 457484b71ca03640e7ac505732f545a0a03c0294
reviewedBlob: b6c076f5edc5bd75cb5d8a5c5575a149b08d251b
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/classification.py"
  - "src/squadron/providers/auth.py"
  - "docs/COMMANDS.md"
  - "src/squadron/pipeline/run_lock.py"
  - "CHANGELOG.md"
  - "src/squadron/pipeline/resume_options.py"
  - "src/squadron/cli/commands/run_background.py"
  - "src/squadron/cli/background/launcher.py"
searches:
  - "grep from squadron\\.cli import|squadron\\.cli:app|import squadron\\.cli\\b|from squadron import cli in /Users/manta/source/repos/manta/squadron"
  - "grep squadron\\.cli|\\[project\\.scripts\\]|^sq\\s*=|tool\\.ruff|extend-select|select\\s*= in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep squadron\\.cli['\"]|squadron\\.cli:|\"squadron\\.cli\" in /Users/manta/source/repos/manta/squadron"
  - "grep \\.log['\"]|LOG_SUFFIX|runs_dir\\s*/|_runs_dir\\s*/ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep STATE_READ_ERRORS\\s*[:=]|_SLUG_RE\\s*=|_RUN_ID_RE\\s*=|RUN_ID_PATTERN|def __init__\\(self, runs_dir|def _run_record_identity|def _normalize_pipeline_arg|def check_run_id|def _announce_run_id in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def pipeline_identity|def pipeline_file_path in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep def resolve_review_profile|def review_profile_source in /Users/manta/source/repos/manta/squadron/src/squadron/review/profile_resolution.py"
  - "grep profile in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep _load_env_file|def main_callback|@app.callback|logging\\.|basicConfig|\\.env in /Users/manta/source/repos/manta/squadron/src/squadron/cli/app.py"
  - "grep def resume_options\\b|needs_terminal|def resume_options\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/resume_options.py"
  - "grep \\.log|Popen|stdout=|runs_dir in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/pause_command.py"
  - "grep run --background|run_background|--background|log_path|sq runs prune|--after in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "grep background|482 in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep background|--after in /Users/manta/source/repos/manta/squadron"
  - "grep resolve_auth_strategy_for_profile|def profile_credentials in /Users/manta/source/repos/manta/squadron/src"
  - "grep api_key|base_url|resolve_auth_strategy in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/provider.py"
  - "grep def check_from_step|def narrow_for_run|def narrow_for_params|def narrow_until_for_params|def classify_for_run in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def apply_until|def check_until_flags|def apply_producer_only|raise typer\\.BadParameter|typer\\.Exit|raise typer|rprint in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep . in /Users/manta/source/repos/manta/squadron/src/squadron/core/file_lock.py"
  - "grep Windows|win32 in /Users/manta/source/repos/manta/squadron"
  - "grep \\.claim\\(|locked_run_log|remove_stray_logs|find_matching_run in /Users/manta/source/repos/manta/squadron/src"
  - "grep RunHeartbeat|claim|RuntimeError in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/item_resume.py"
  - "grep pytest|tests/load|pyright|runs-on|ruff in /Users/manta/source/repos/manta/squadron/.github/workflows"
  - "grep requires-python|testpaths|addopts|markers|\"tests|include =  in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep def run_outcome\\b in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_outcome.py"
  - "grep def _refuse_verifiers|MissingKeyError|unusable_alias_reason in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep monitor|auth status|localhost|sq-monitor|\\.env|sys\\.argv in /Users/manta/source/repos/manta/squadron/project-documents/user/slices"
  - "grep base_url=|localhost|resolve_auth_strategy_for_profile in /Users/manta/source/repos/manta/squadron/tests/providers"
  - "grep interactive|INTERACTIVE_CHECKPOINT|isatty in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep ProfileName\\.GEMINI|name=\"gemini\"|GOOGLE_API_KEY|GEMINI_API_KEY|vertex|application_default in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep merged_params|\\{\\*\\*params|\\*\\*merged|params=\\{|_fan_out_aggregate|def _execute_fan_out in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
turns: 43
promptTokens: 2752687
cachedTokens: 2500149
cacheWriteTokens: 252512
completionTokens: 34712
durationSeconds: 222.2
costUsd: 1.664316
runId: run-20261225-p6-85865702
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "An unconfirmed start discards why it was unconfirmed and can blame the worker for the launcher's own kill"
    location: "src/squadron/cli/commands/run_background.py:264-265"
  - id: F002
    severity: note
    category: correctness
    summary: "The credential check ignores a run-level `profile` for fan-out model lists"
    location: "src/squadron/pipeline/classification.py:344"
  - id: F003
    severity: note
    category: correctness
    summary: "A claim does not check that the run is unchanged since the resume point was computed"
    location: "src/squadron/pipeline/state.py:593-605"
  - id: F004
    severity: note
    category: correctness
    summary: "Reading the lock holder will always warn on Windows"
    location: "src/squadron/pipeline/run_lock.py:180"
---

# Review: code — slice 482

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $1.6643 |

## Findings

### [CONCERN] An unconfirmed start discards why it was unconfirmed and can blame the worker for the launcher's own kill

When `go` was sent and the run was recorded, `_attempt` returns `_unconfirmed(run_id)` and drops both `start.result` and `failure`. The message always says the "worker ended before it confirmed the start. Its log may say why" (lines 284-289). That is wrong or incomplete in three cases:

- **Launcher timeout.** `started` does not arrive within `STARTED_TIMEOUT_S`, so `_Start.wait` kills the worker (`launcher.py:113-114`). The worker did not end by itself, and SIGTERM leaves nothing in its log. The launcher logs a warning only if SIGTERM is ignored (`launcher.py:155`). A slow start therefore looks like a crash, with no evidence anywhere.
- **Ctrl-C.** The "Interrupted" failure built at line 257 is replaced by the same text, although the user's interrupt stopped the worker.
- **Worker sent `failed` after recording the run.** Its own kind and message are thrown away. The text may be in the log, but the JSON does not carry it.

`docs/COMMANDS.md:819` says the same thing ("its process ended before it confirmed the start").

Keep the `start_unconfirmed` kind, but put the cause in `message`: timed out and stopped, interrupted, or the worker's own message. Log a WARNING in the launcher when it stops a worker for a timeout. The "silent after the record" case in `tests/cli/background/failure_cases.py` can then assert the timeout wording; it currently checks only for `sq run --resume `.

Reviewer: sonnet-high

### [NOTE] The credential check ignores a run-level `profile` for fan-out model lists

`_classify_alias_set` fills `run_profiles` from each alias's own profile. A dispatch run through the one-shot agent takes an explicit `profile` param first (`dispatch.py:710-718`), and run params are merged into action params (`executor.py:1219`).

So a `fan_out` literal list (`classification.py:573`) run with `--param profile=X` checks the wrong profiles. It can refuse a run that would work, or miss that `X` has no key. `_run_profile` already handles this for single aliases. I did not trace the fan-out branch execution itself, so confirm it passes the param through.

Reviewer: sonnet-high

### [NOTE] A claim does not check that the run is unchanged since the resume point was computed

`claim()` refuses only a live owner. `run()` computes `resume_from` well before the claim, and in between come session setup and, in the background, the `ready`/`go` exchange. If another resume claims, finishes and finalizes in that window, the second one claims successfully and re-runs from its stale resume point.

The window is narrow and needs a very short first resume, such as `--decision accept`. Comparing `updated_at` inside the claim lock would close it.

Reviewer: sonnet-high

### [NOTE] Reading the lock holder will always warn on Windows

`msvcrt.locking` locks are mandatory and cover byte 0 (`core/file_lock.py:39-44`). `_read_holder` reads that byte through another handle, so on Windows it should fail with `PermissionError`. Every refused run lock would then log "cannot read the holder".

The holder is used only by background starts, which Windows does not support, so the effect is log noise. I have not verified this on Windows, and CI runs only on Ubuntu. Reading the holder only on supported platforms, or locking a byte past the process id, would avoid it.

Reviewer: sonnet-high

### Run Digest

- Response length: 3720 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 2752687 / 2500149 / 252512 / 34712 / not computed
- Duration: 222.2 s
- Cost: $1.66
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
