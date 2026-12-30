---
docType: review
layer: project
reviewType: code
slice: mcp-server-for-pipelines
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/483-slice.mcp-server-for-pipelines.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: 7c84a6648cadb2c7f2ffc19293261e6463bdb76e
reviewedBlob: 8f534f6e83abc372e7ab59b5c8d5274922d853f2
reviewedBlobCurrent: true
injected: []
filesRead:
  - "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - "src/squadron/mcp_server/server.py"
  - "src/squadron/mcp_server/sq_command.py"
  - "src/squadron/mcp_server/tool_spec.py"
  - "src/squadron/mcp_server/run_tools.py"
  - "src/squadron/mcp_server/review_tools.py"
  - "src/squadron/review/saved_review.py"
  - "src/squadron/metrology/review_outcome_edit.py"
  - "src/squadron/metrology/review_outcome_store.py"
  - "src/squadron/pipeline/actions/review_outcomes.py"
  - "src/squadron/mcp_server/usage_tools.py"
  - "src/squadron/mcp_server/start_tools.py"
  - "src/squadron/core/file_lock.py"
  - "src/squadron/codehost/metadata_lock.py"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/pipeline/run_listing.py"
  - "src/squadron/cli/commands/stats.py"
  - "src/squadron/stats/effort_report.py"
  - "src/squadron/stats/reviews_report.py"
  - "pyproject.toml"
  - "src/squadron/data/capabilities.toml"
  - "docs/MCP.md"
  - "src/squadron/cli/commands/run_background_checks.py"
  - "src/squadron/cli/background/start_failure.py"
searches:
  - "list_files src/squadron/mcp_server/*.py in ."
  - "grep mcp|typer|click|jsonschema|anyio|sq-mcp in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep mcp|sq-mcp|MCP in /Users/manta/source/repos/manta/squadron/src"
  - "list_files project-documents/user/{slices,tasks}/483* in ."
  - "grep _lock|_acquire|_release|METADATA_LOCK in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _METADATA_LOCK_POLL_SECONDS|CLAIM_RETRY_S|_loaded_history|_records_for|_set_after_run|reviews_report_json|run_report_json|_totals_json in ."
  - "grep def checkout_root|def run_git in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep def slice_effort_report|cwd|get_config|get_typed_config|Path\\.cwd|os\\.getcwd in /Users/manta/source/repos/manta/squadron/src/squadron/stats"
  - "grep def runs_usage_report in /Users/manta/source/repos/manta/squadron/src/squadron/stats/usage_report.py"
  - "grep def list_runs|def check_run_id|def load\\b|def load\\(|STATE_READ_ERRORS\\s*=|def __init__ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep def parse_frontmatter|def split_document|def read_frontmatter in /Users/manta/source/repos/manta/squadron/src/squadron/documents/frontmatter.py"
  - "grep def frontmatter_text in /Users/manta/source/repos/manta/squadron/src/squadron/review/frontmatter_usage.py"
  - "grep def discover_pipelines|def project_pipelines_dir|def _user_pipelines_dir|Path\\.cwd|os\\.getcwd|cwd in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep _project_dir|_CWD_OPTION in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/pipelines.py"
  - "grep def review_file_key|def derive_project_id|def resolve_store_dir in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep def __init__|def store_dir|def write_record|def delete_record|def iter_records|def load_record|mkdir|\\.replace\\(|\\.tmp in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/store.py"
  - "grep outcome_store|\\.write_record\\(|\\.delete_record\\(|metrology_outcome_store in /Users/manta/source/repos/manta/squadron/src"
  - "list_files docs/MCP.md in ."
  - "grep anyio|jsonschema in /Users/manta/source/repos/manta/squadron/uv.lock"
  - "grep ^\\s*(import anyio|from anyio) in /Users/manta/source/repos/manta/squadron/src"
  - "grep def pipeline_document|def render_outcomes|source.*AFTER_RUN|OUTCOME_MEANINGS\\s*[:=]|ANSWERABLE_OUTCOMES\\s*[:=] in /Users/manta/source/repos/manta/squadron/src/squadron/review/outcomes/vocabulary.py"
  - "grep def run_outcome\\b|def run_outcome\\(|\"reviews\"|def _reviews|review_file|\"path\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_outcome.py"
  - "grep def planned_slice|def artifacts_usage_report|def task_file_paths|def load\\(cls in /Users/manta/source/repos/manta/squadron/src/squadron/stats"
  - "grep [Ww]indows|win32 in /Users/manta/source/repos/manta/squadron"
  - "grep def check_platform in /Users/manta/source/repos/manta/squadron/src/squadron/cli/background"
  - "grep def param_pairs|def _param_pairs in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep paused_run|untrusted_text|UNTRUSTED_PAUSE_TEXT in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep sys\\.platform|SUPPORTED_PLATFORMS\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/cli/background"
  - "grep review show|outcome set|sq-mcp|MCP\\.md in /Users/manta/source/repos/manta/squadron"
  - "grep sq\\.exe|\"sq\"|\\.exe in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep UNTRUSTED_PAUSE_TEXT = tuple\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_document.py"
  - "grep Exit\\(|code=|exit_code|_EXIT|printed_failure\\(.*code in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run_background.py"
  - "grep raise typer|sys\\.exit|typer\\.Exit|def print_start in /Users/manta/source/repos/manta/squadron/src/squadron/cli/background"
  - "grep with_ahundred_runs in /Users/manta/source/repos/manta/squadron"
turns: 59
promptTokens: 3436199
cachedTokens: 3172615
cacheWriteTokens: 263552
completionTokens: 31085
durationSeconds: 193.9
costUsd: 1.692182
runId: run-20261226-p6-73912a6c
squadronVersion: 0.26.4
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`sq-mcp` exits at startup on Windows"
    location: "src/squadron/mcp_server/sq_command.py:38"
  - id: F002
    severity: concern
    category: security-hygiene
    summary: "`start_pipeline` can return model-written text, but its description does not say to treat it as data"
    location: "src/squadron/mcp_server/start_tools.py:108-112"
  - id: F003
    severity: note
    category: performance-resource
    summary: "Some blocking work runs on the server's event loop"
    location: "src/squadron/mcp_server/sq_command.py:48"
  - id: F004
    severity: note
    category: documentation-drift
    summary: "Wording and naming slips"
    location: "src/squadron/mcp_server/run_tools.py:179-180"
---

# Review: code — slice 483

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 5 findings | $1.6922 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | dependency-config-debt | CONCERN | src/squadron/mcp_server/server.py:13 | `anyio` is imported directly but not declared as a dependency |

## Findings

### [CONCERN] `sq-mcp` exits at startup on Windows

`sq_path()` returns `<interpreter dir>/sq`. On Windows the installed console script is `sq.exe`, so `main()` (`src/squadron/mcp_server/server.py:72-73`) finds `is_file()` false and exits with "there is no sq … Install squadron again". Reinstalling would not help.

This disables all eight tools, including the six that never run `sq`. The project supports Windows (`docs/QUICKSTART.md` has a Windows section, and `core/file_lock.py` has a Windows branch). `docs/MCP.md:135` limits only background runs to macOS and Linux. I did not run this on Windows.

`shutil.which("sq", path=str(Path(sys.executable).parent))` handles the `.exe` suffix and still ignores `PATH`. `main()` and `_SqProcess` would need to handle its `None` result. Add a test for the Windows file name.

Reviewer: sonnet-high

### [CONCERN] `start_pipeline` can return model-written text, but its description does not say to treat it as data

On `paused_run_exists`, the error carries the whole start document. Its `paused_run` is a full `run_outcome()` document (`cli/commands/run_background_checks.py:46-52`), which includes model-written `checkpoint` and `unfinished_pause` text such as `question` and `reply`.

`START_PIPELINE.details` omits `JUDGE_MODEL_TEXT`. That breaks the rule stated at `tool_spec.py:32` ("every tool whose result can hold text from outside") and the design's D4. The general sentence in `instructions` reduces the risk. Add `JUDGE_MODEL_TEXT` to the description and assert it in a test.

Reviewer: sonnet-high

### [NOTE] Some blocking work runs on the server's event loop

`run_start()` creates two temporary files and calls `Popen` directly on the loop. `_started()` (`sq_command.py:119-120`) then reads and parses the output there too. `_success()` (`server.py:184-186`) serializes and re-parses each result on the loop, and `read_review` findings have no size cap.

The Python rules ask for under 1 ms of synchronous work in async code, and process creation can exceed that. With one client the stall is unlikely to matter. If you move the spawn into `in_thread`, use `finish_if_cancelled=True` so a cancelled call cannot leave a process behind.

Reviewer: sonnet-high

### [NOTE] Wording and naming slips

- **`check_run` description:** "Give directory only for an old run that did not record its own: the call then fails with directory_unknown" reads as though passing `directory` causes the failure. An agent reads this text, so say: "If the call fails with directory_unknown, pass directory."
- **Test name:** `tests/load/test_run_outcome_latency.py:28` now reads `..._with_ahundred_runs`, apparently a side effect of renaming `_hundred_runs` to `hundred_runs`.

Reviewer: sonnet-high

### Run Digest

- Response length: 3275 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 59
- Tokens — prompt / cached / cache write / completion / reasoning: 3436199 / 3172615 / 263552 / 31085 / not computed
- Duration: 193.9 s
- Cost: $1.69
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
