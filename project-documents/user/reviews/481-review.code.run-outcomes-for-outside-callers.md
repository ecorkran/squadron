---
docType: review
layer: project
reviewType: code
slice: run-outcomes-for-outside-callers
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: 33f03deb8d2f9333a672a3a7893f38b151e062f8
reviewedBlob: c8aca3078d529d9e72569bbcbf6ba5c553a7c24c
reviewedBlobCurrent: true
revision_number: 2
runId: run-20261225-p6-090395b5
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`sq pipelines list --json` crashes on a pipeline file that is not UTF-8"
    location: "src/squadron/cli/commands/pipelines.py:63"
---

# Review: code — slice 481

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 0, closed 0

No reviewer was called: the round changed no reviewable file.



## Earlier findings

Round diff: e3ee95d757dad97a0da7687bdaaee06182540200..33f03deb8d2f9333a672a3a7893f38b151e062f8.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/squadron/cli/commands/pipelines.py:63 | `sq pipelines list --json` crashes on a pipeline file that is not UTF-8 | open | byte_identical | the round changed no reviewable file |

## Findings

### [CONCERN] `sq pipelines list --json` crashes on a pipeline file that is not UTF-8
carried-from: 0

`discover_pipelines` catches only `(OSError, yaml.YAMLError, PydanticValidationError)` (`loader.py:313`). `UnicodeDecodeError` is a `ValueError`, so one such file in the `--cwd` project raises a traceback and no list is printed. An outside caller gets no JSON at all.

- **Untested path:** `show --json` handles this, and its test includes `b"\xff"`. `list` has no broken-file test.
- **Wrong comment:** `run_resume.py:53-55` says `_DEFINITION_ERRORS` is "the set discover_pipelines narrows to". It now includes `UnicodeDecodeError`, which `discover_pipelines` does not catch.

Add `UnicodeDecodeError` to the `except` in `discover_pipelines`, and add a `list --json` test with a bad file.

A related point: when a broken project file hides a built-in, `list --json` skips it and reports the built-in as the source. `show --json` exits 1 for the same name.

Reviewer: sonnet-high

### Run Digest

- Response length: 61 chars
- Response is newline-free: yes
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: not computed
- Tokens — prompt / cached / cache write / completion / reasoning: not computed / not computed / not computed / not computed / not computed
- Duration: not computed
- Cost: not reported
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
