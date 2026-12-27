---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 447
  url: https://github.com/ecorkran/squadron/pull/447
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/447
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: 63646aad12f277af2e3e4258aaf66e7d410e4fe5
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/providers/codex/agent.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/providers/codex/reviewer_limits.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/providers/sdk/provider.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/review/review_client.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/pr/composer.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/review/command_review/config.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/providers/sdk/settings.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/docs/COMMANDS.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/README.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/providers/sdk/tool_names.py"
searches:
  - "grep AgentConfig\\(|reads_only_cwd|command_agent_config|CLAUDE_SETTINGS|claude_settings in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca"
  - "grep . in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/providers/sdk/confinement.py"
  - "grep run_review_with_profile|judge in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron"
  - "grep allowed_tools|permission_mode in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/review/builtin_templates"
  - "list_files **/openai_codex/**/*.py in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca"
  - "grep run_agent_call|create_agent\\(|run_review_with_profile\\(|open_pipeline_session\\(|ClaudeAgentOptions\\(|AsyncCodex\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron"
  - "grep claude_settings in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/config/keys.py"
  - "list_files **/templates/*.yaml in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron"
  - "list_files **/site-packages/openai_codex/{api,async_client,client,_run,_approval_mode,_sandbox}.py in /Users/manta"
  - "grep allowed_tools|permission_mode|setting_sources|hooks|is_judge in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/data/templates"
  - "grep setting_sources_override|setting_sources= in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron"
  - "grep allowed_tools|permission_mode in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/review/templates/__init__.py"
  - "grep def resolve_effective_tools in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/tools"
  - "grep sandbox\\s*=|\"sandbox\"|`sandbox in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca"
  - "grep blockReads|read any file|reads_only_cwd|sandbox.*review|review.*sandbox in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca"
  - "grep \"cwd\"\\]|show-toplevel|toplevel in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/cli/commands/review.py"
  - "grep def _resolve_cwd|def _resolve_setting_sources|cwd = |\"cwd\" in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/cli/commands/review.py"
  - "grep def resolve_repo_cwd in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron"
  - "grep _make_template|def test_|bash in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/tests/review/test_pr_settings_isolation.py"
  - "grep BASH_NAME\\s*=|READ_TOOL_NAMES in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/src/squadron/tools/builtin"
  - "grep blockReads|reads_only|settings in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/tests/review/command_review"
  - "grep _mcp_servers|_thread_config|RUNTIME_ENV|GIT_CONFIG_GLOBAL in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-447-37cd6bca/tests"
turns: 33
promptTokens: 764157
cachedTokens: 686349
cacheWriteTokens: 77788
completionTokens: 13828
durationSeconds: 94.0
costUsd: 0.519536
squadronVersion: 0.26.8
findings:
  - id: F001
    severity: concern
    category: security-hygiene
    summary: "A wider sandbox pin also turns off the protection against a hostile checkout"
    location: "src/squadron/providers/codex/agent.py:270-279"
  - id: F002
    severity: note
    category: error-handling-observability
    summary: "The new `config/read` request has no timeout"
    location: "src/squadron/providers/codex/reviewer_limits.py:76-78"
  - id: F003
    severity: pass
    category: security-hygiene
    summary: "The read limit reaches both review builders"
    location: "src/squadron/review/review_client.py:346"
---

# Review: code — PR #447

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.5195 |

## Findings

### [CONCERN] A wider sandbox pin also turns off the protection against a hostile checkout

When `_is_limited_reviewer` returns `False`, `_start_thread` sends `config=None` (`agent.py:245`). That drops the filesystem profile, and also:

- the `untrusted` marking of the checkout
- the switches that turn off MCP servers, apps, plugins and hooks
- `web_search: disabled`

Only the filesystem profile conflicts with a pinned sandbox. By the module's own docstring (`reviewer_limits.py:4-7`), without the `untrusted` marking a pull request to a trusted repository can start a program on the operator's machine. With `sandbox = "workspace-write"` pinned, that is still true.

An operator can easily end up with this pin. `_READ_ONLY_WRITES_REFUSAL` (`agent.py:39-42`) tells them to set exactly that value so write steps work. The warning (`agent.py:47-50`) only says the review "is not limited to reading its directory". `docs/COMMANDS.md:250` says the pin "loses all of the above", but someone pinning a sandbox for write steps is unlikely to expect it to allow code execution during a review.

**Fix:**
- Apply `projects`, `features`, `web_search` and `mcp_servers` whenever `reads_only_cwd` is set.
- Leave out only `default_permissions` and `permissions` when the sandbox is pinned wider.
- Update `test_a_pinned_wider_sandbox_is_kept_and_reported` (`tests/providers/codex/test_agent.py:199-212`), which currently asserts `config is None`, and the sentence in `docs/COMMANDS.md`.

Reviewer: sonnet-high

### [NOTE] The new `config/read` request has no timeout

`_start_thread` runs outside the `codex.turn_timeout_s` block in `_run_turn`. If the runtime stops answering `config/read`, I see nothing in `agent.py` that would end the wait or log it. The existing `thread_start` call has the same gap. One `asyncio.timeout` around both, raising `ProviderTimeoutError`, would cover them.

Reviewer: sonnet-high

### [PASS] The read limit reaches both review builders

- **Both builders set the flag:** `run_review_with_profile` and `command_agent_config` set `reads_only_cwd=True`. The review and judge callers I found by search go through one of them.
- **Claude settings:** `cli_settings` merges the block into any existing settings without dropping other permission keys. The merged value is also what `confined_cli_options` inspects.
- **Built-in templates:** the ones I searched declare `setting_sources: []`, and none declares `bash`.
- **Unknown MCP servers:** if Codex fails to report them with a `CodexError`, the review stops before a thread starts. A unit test covers this.

Reviewer: sonnet-high

### Run Digest

- Response length: 2892 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 33
- Tokens — prompt / cached / cache write / completion / reasoning: 764157 / 686349 / 77788 / 13828 / not computed
- Duration: 94.0 s
- Cost: $0.52
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
