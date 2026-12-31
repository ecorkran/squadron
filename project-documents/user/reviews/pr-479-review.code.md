---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 479
  url: https://github.com/ecorkran/squadron/pull/479
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/479
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 8de181c84e4613b838458d25f30fed35ada00728
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/tests/cli/test_review_pr.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/tests/codehost/fake_runner.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/tests/pipeline/test_git_ops.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/tests/pipeline/test_compact_integration.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/src/squadron/pipeline/steps/protocol.py"
searches:
  - "grep def (producer_env|resume|replay|classify)\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/src"
  - "grep class (ProcessRunner|CodeHost|AgentProvider|CfClientProtocol|StepType|CaseKindRunner|ReplaySandbox)\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/src"
  - "grep pyright|tests/ in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/pyproject.toml"
  - "grep def producer_env|setting_sources=None|format_review_markdown\\(|def _commit\\(|_probe_factory|ProjectId\\(.*source=\" in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/tests"
  - "grep def run\\($|def run\\(self, argv in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/tests"
  - "grep ^from|^import|^    ProcessResult|replace_env|class _FakeRunner|class FakeProcessRunner in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/tests/codehost/test_worktree.py"
  - "grep _probe_factory|factory\\(tmp_path|\\.factory\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/tests/tools"
  - "grep class CfClientProtocol|class AgentProvider in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/src"
  - "grep make_run_command in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/src"
  - "grep class SliceInfo|class ReviewTemplate\\b|class ProjectIdSource|class ProviderCapabilities in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/src"
  - "grep class JailSpec|ToolFactory\\b.*=|type ToolFactory in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/src/squadron/tools/models.py"
  - "grep list_unresolved_discussions|def assemble_pr_metadata in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/src/squadron"
  - "grep def serves_host|def runner\\(|def __init__ in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/src/squadron/codehost/github_cli.py"
  - "grep tool_requests|CF_TOOLS|FakeSandbox\\(.*profiles|\\.profiles == in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/tests/benchmark"
  - "grep SliceInfo = \\{|-> SliceInfo:|SliceInfo\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/tests"
  - "grep description=None in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/tests"
  - "grep \\.factory\\((?!.*JailSpec)|_factory\\((tmp_path|str\\(tmp_path|cwd|root|Path) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/tests"
  - "grep factory\\(tmp_path|factory\\(Path|factory\\(str\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/tests"
  - "grep slice 914|\\b914\\b.*(dropped|deferred|status)|\\(914\\) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc"
  - "grep _FakeCfClient|class .*FakeHost|class .*Provider\\b.*:$ in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-479-d4e4cbbc/tests/events/test_registry.py"
turns: 27
promptTokens: 699729
cachedTokens: 603559
cacheWriteTokens: 96152
completionTokens: 10032
durationSeconds: 62.7
costUsd: 0.546491
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: type-contract-debt
    summary: "Tool factory is still called with a path instead of a `JailSpec`"
    location: "tests/tools/test_models.py:23"
  - id: F002
    severity: note
    category: documentation-drift
    summary: "`_FakeHost` docstring overstates what fails"
    location: "tests/cli/test_review_pr.py:128"
  - id: F003
    severity: note
    category: documentation-drift
    summary: "The dropped slice 914 is still listed as open"
    location: "pyproject.toml:115"
  - id: F004
    severity: pass
    category: test-debt
    summary: "Fakes and inputs match the code elsewhere"
    location: "tests"
---

# Review: code — PR #479

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.5465 |

## Findings

### [CONCERN] Tool factory is still called with a path instead of a `JailSpec`

`_probe_factory` now declares `jail: JailSpec`, but `test_factory_returns_callable_executor` still calls `descriptor.factory(tmp_path)` at `tests/tools/test_models.py:54`. The wrong input has moved from the definition to the call site. `ToolFactory` is `Callable[[JailSpec], ToolExecutor]` (`src/squadron/tools/models.py:69`), so pyright should reject this call.

The test still passes because the f-string accepts any object, and the `str(tmp_path) in result.content` assertion at line 58 matches the bare path. So it doesn't check that the factory receives a `JailSpec`. This is the only call of this kind that my search of `tests/` found.

To fix it:
- Build `jail = JailSpec.rooted_at(tmp_path)` and pass that to the factory.
- Return `ToolResult(f"{jail.root}:{args}")` from the probe.
- Assert on `str(jail.root)`.

Reviewer: sonnet-high

### [NOTE] `_FakeHost` docstring overstates what fails

The docstring says any other call runs `gh`, which nothing scripts. `serves_host` and the `runner` property are inherited from `GitHubCli` and run no process, so they succeed (`src/squadron/codehost/github_cli.py:173-189`). This doesn't affect the current tests, because `assemble_pr_metadata` only calls `list_unresolved_discussions`. "Any other call that runs a process fails" would be accurate.

Reviewer: sonnet-high

### [NOTE] The dropped slice 914 is still listed as open

The PR says slice 914 is dropped. The pyright comment still cites it, and `project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:183` still shows it as an unchecked item. A reader would think type checking `tests/` is still planned. Marking the slice as dropped in the plan would settle this.

Reviewer: sonnet-high

### [PASS] Fakes and inputs match the code elsewhere

I checked these against the source or the test that uses them:
- **Signatures:** `producer_env(profile, tools)`, the `resume` stub and the `replace_env` pass-through match their protocols. `test_worktree.py` already imports the types its new annotations use.
- **Added members:** the new members on the provider, cf client and step type fakes satisfy `AgentProvider`, `CfClientProtocol` and `StepType`.
- **Inputs:** `format_review_markdown` now gets a review type, `_failure_slice_info` has every required `SliceInfo` key, and `ProjectIdSource.REMOTE` exists.
- **Duplicate helper:** the remaining `_commit` in `test_git_ops.py` does the same thing as the one removed.

Reviewer: sonnet-high

### Run Digest

- Response length: 2837 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 27
- Tokens — prompt / cached / cache write / completion / reasoning: 699729 / 603559 / 96152 / 10032 / not computed
- Duration: 62.7 s
- Cost: $0.55
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
