---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 450
  url: https://github.com/ecorkran/squadron/pull/450
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/450
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: bd733b93a41af1d490557c28c76e3261a696c150
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron/cli/commands/cwd_resolution.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron/cli/background/start_failure.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron/cli/commands/review.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron/review/git_utils.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron/cli/commands/pr.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron/cli/commands/review_pr.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron/config/keys.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron/config/manager.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/tests/review/test_config_cwd.py"
searches:
  - "grep resolve_repo_cwd|resolve_cwd|_resolve_cwd|DIRECTORY_MISSING|printed_failure in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097"
  - "grep get_config\\(\\s*[\"']cwd[\"']|[\"']cwd[\"']|StartFailure\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron"
  - "grep def find_git_root in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron/review/git_utils.py"
  - "grep def get_config|def load_config|def resolve_config|def project_config_path|Path\\(cwd\\) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron/config"
  - "grep expanduser in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron"
  - "grep def run_git\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron"
  - "grep resolve_cwd|resolve_repo_cwd|get_config\\(\"cwd\"\\)|review_background|cwd in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron/cli/commands/review_background.py"
  - "grep def _bounded in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron/review/git_utils.py"
  - "grep resolve_repo_cwd|--cwd|cwd = \"\\./|configured in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/README.md"
  - "grep 449|missing configured|configured .?cwd in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097"
  - "grep \"~/|'~/|expanduser|DIRECTORY_MISSING|cwd in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron/pipeline/recorded_directory.py"
  - "grep StartFailure|printed_failure|resolve_repo_cwd|_run_revise_loop_if_requested\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron/cli/commands/pr.py"
  - "grep basicConfig|lastResort|setLevel\\(logging\\.INFO\\) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-450-c40f3097/src/squadron/cli"
turns: 24
promptTokens: 380961
cachedTokens: 336964
cacheWriteTokens: 43981
completionTokens: 8562
durationSeconds: 55.8
costUsd: 0.295763
squadronVersion: 0.26.9
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A `~` folder that exists is reported as missing"
    location: "src/squadron/cli/commands/cwd_resolution.py:69-80"
  - id: F002
    severity: note
    category: error-handling-observability
    summary: "The fallback to the current directory is not visible"
    location: "src/squadron/cli/commands/cwd_resolution.py:73"
  - id: F003
    severity: note
    category: documentation-drift
    summary: "The docstring's reasoning does not hold in every case"
    location: "src/squadron/cli/commands/cwd_resolution.py:64-67"
  - id: F004
    severity: pass
    category: correctness
    summary: "The main fix and its tests"
    location: "tests/cli/test_cwd_resolution.py:80-133"
---

# Review: code — PR #450

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.2958 |

## Findings

### [CONCERN] A `~` folder that exists is reported as missing

`Path(directory).is_dir()` at line 69 checks the path before `~` is expanded. The expansion at line 71 is only used to decide whether to fall back.

- **Existing folder:** with `cwd = "~/repos/app"` and that folder present, `is_dir()` is false. The expanded path is absolute, so the command exits with `there is no directory ~/repos/app`, which is untrue.
- **`--cwd`:** the same happens when the shell passes `~` through unexpanded, such as a quoted `--cwd "~/repos/app"`.
- **Unknown user:** `~nosuchuser/x` makes `expanduser()` raise `RuntimeError`, so the user gets a traceback instead of the one-line error.

`load_config` (`src/squadron/config/manager.py:88-108`) does not expand `~`, so the raw string reaches this function. This probably did not work before either, since git cannot run in a literal `~` path. The new message now points the user at the wrong problem.

To fix it, expand `~` first, run `is_dir()` on the expanded path and return that path. Keep the "uses `~`" decision for the fallback based on the original string, and handle the `RuntimeError`.

The tests only cover a missing `~` folder (`tests/cli/test_cwd_resolution.py:104`). Add a case with `HOME` set to `tmp_path` and an existing `~/repo`.

Reviewer: sonnet-high

### [NOTE] The fallback to the current directory is not visible

The substitution is logged at INFO. I found no logging setup in `src/squadron/cli` that would show INFO at this point, and `pr.py` attaches its code host logging only after this call. A mistyped relative `cwd` in a project config is therefore ignored without any sign.

The project rules ask for failure modes to be observable at WARNING or above, and no test asserts this log. Staying quiet is reasonable for a user-wide setting, where a warning would repeat in every repository without the folder. If you want both, you could warn only when the value comes from the project config.

Reviewer: sonnet-high

### [NOTE] The docstring's reasoning does not hold in every case

The docstring says only the repository around the folder is used, and that a folder below the process directory is in the same one. There are two exceptions:

- **Outside a repository:** `resolve_repo_cwd` uses the folder itself (line 58). The fallback then makes the whole process directory the reviewing agent's root, for example `$HOME`. That is the same as having no `cwd` set.
- **Nested repositories:** if the missing folder sits inside a submodule or nested clone below the current directory, the outer repository is used instead of the inner one.

Both are narrow cases, so stating the limits in the docstring is enough.

Reviewer: sonnet-high

### [PASS] The main fix and its tests

The new tests use real git repositories, including a subdirectory and a bare clone. They cover missing absolute, `..`, `~` and `--cwd` paths, and check the failure kind and message. The error goes to stderr through the existing `printed_failure` helper. The two updated tests in `tests/review/test_config_cwd.py` now use real folders and still check flag and config precedence.

Reviewer: sonnet-high

### Run Digest

- Response length: 3430 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 24
- Tokens — prompt / cached / cache write / completion / reasoning: 380961 / 336964 / 43981 / 8562 / not computed
- Duration: 55.8 s
- Cost: $0.30
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
