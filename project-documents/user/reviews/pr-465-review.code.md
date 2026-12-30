---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 465
  url: https://github.com/ecorkran/squadron/pull/465
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/465
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: f124d2266f21ea1cb8f8f9bfa6d21565136a4523
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-465-971c7ae4/src/squadron/pipeline/loader.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-465-971c7ae4/src/squadron/core/yaml_file.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-465-971c7ae4/src/squadron/pipeline/pipeline_listing.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-465-971c7ae4/src/squadron/cli/commands/pipelines.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-465-971c7ae4/src/squadron/pipeline/run_resume.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-465-971c7ae4/tests/pipeline/test_loader.py"
searches:
  - "grep discover_pipelines|pipeline_identity in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-465-971c7ae4"
  - "grep class PipelineSchema in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-465-971c7ae4/src/squadron/pipeline/schema.py"
turns: 9
promptTokens: 96743
cachedTokens: 73064
cacheWriteTokens: 23673
completionTokens: 3608
durationSeconds: 24.0
costUsd: 0.138441
squadronVersion: 0.26.14
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A file that `sq run` ignores can now remove a working pipeline from the list"
    location: "src/squadron/pipeline/loader.py:328"
  - id: F002
    severity: pass
    category: correctness
    summary: "The reported case is fixed and tested"
    location: "tests/pipeline/test_loader.py:195-222"
---

# Review: code — PR #465

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.1384 |

## Findings

### [CONCERN] A file that `sq run` ignores can now remove a working pipeline from the list

`broken.add(pipeline_name)` assumes the failing file is the one `load_pipeline` would pick. `_find_by_identity` (`loader.py:148-150`) chooses differently from the scan at `loader.py:308` in two ways.

1. **Non-regular files:** `_find_by_identity` requires `path.is_file()`, but the discovery loop does not.
   - A dangling symlink such as `~/.config/squadron/pipelines/p4.yaml`, for example left over from a dotfiles setup, is returned by `glob`. So is a directory named `p4.yaml`.
   - `load_yaml_file` raises an `OSError` for either, so `p4` is added to `broken` and leaves the list.
   - `sq run p4` skips that entry and runs the built-in.
   - Before this change the built-in was correctly listed, so this is a regression.

2. **Names differing only in case, in one directory (case-sensitive filesystems):** `_find_by_identity` takes the first file in sorted order (`P4.yaml` before `p4.yaml`), while discovery lets the last one win.
   - With a valid `P4.yaml` and a broken `p4.yaml`, the name is now hidden although `sq run p4` works.
   - With a broken `P4.yaml` and a valid `p4.yaml`, `broken.discard` at `loader.py:322` puts the name back on the list although `sq run p4` fails.

To fix both, make discovery consider the same candidates as resolution. Skip entries where `not yaml_path.is_file()`, logging a warning so a dangling link is still visible. Within each directory, evaluate only the first file for each identity. Add a test with a dangling symlink over a built-in name, asserting that the built-in stays listed.

Reviewer: sonnet-high

### [PASS] The reported case is fixed and tested

The parametrized test covers a broken project file and a broken user file, using an upper-case file name (`P4.yaml`). It checks that:
- the name is left off the list and other pipelines remain
- the warning names the file
- `load_pipeline` fails on that same file

A second test confirms that a valid project file still wins over a broken user file. The docstring states the new exclusion rule.

Reviewer: sonnet-high

### Run Digest

- Response length: 2404 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 9
- Tokens — prompt / cached / cache write / completion / reasoning: 96743 / 73064 / 23673 / 3608 / not computed
- Duration: 24.0 s
- Cost: $0.14
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
