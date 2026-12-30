---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 437
  url: https://github.com/ecorkran/squadron/pull/437
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/437
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: 4098f4843d61478f191c51b9eb1dd9838db4482e
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-437-6d1e8181/src/squadron/review/templates/__init__.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-437-6d1e8181/src/squadron/pipeline/loader.py"
  - "/Users/manta/.cache/uv/archive-v0/qZvMwF4ValOL_nMs/lib/python3.13/site-packages/yaml/reader.py"
searches:
  - "grep safe_load|yaml\\.load\\b|yaml\\.load\\(|load_yaml_file|CSafeLoader|SafeLoader in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-437-6d1e8181/src"
  - "grep load_template\\(|load_pipeline_file\\(|load_compaction_template\\(|_parse_template\\(|load_recipe\\(|yaml\\.YAMLError|YAMLError|MarkedYAMLError|problem_mark in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-437-6d1e8181"
  - "list_files **/yaml/{loader,reader,composer,constructor,__init__,cyaml,error,scanner,parser}.py in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-437-6d1e8181"
  - "list_files **/site-packages/yaml/reader.py in /Users/manta/.cache/uv"
  - "list_files **/yaml/reader.py in /Users/manta/.cache/uv"
  - "grep load_all_templates|load_builtin_templates in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-437-6d1e8181/src"
  - "grep _LOAD_ERRORS in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-437-6d1e8181/src/squadron/cli/commands/run.py"
  - "grep def scan_to_next_token|while self\\.peek\\(\\) == ' '|that cannot start any token|\\\\t in /Users/manta/.cache/uv/archive-v0/qZvMwF4ValOL_nMs/lib/python3.13/site-packages/yaml/scanner.py"
turns: 12
promptTokens: 190134
cachedTokens: 144164
cacheWriteTokens: 45960
completionTokens: 6877
durationSeconds: 46.3
costUsd: 0.267532
squadronVersion: 0.26.5
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "The error loses the file path when a file has a control character"
    location: "src/squadron/core/yaml_file.py:28-29"
  - id: F002
    severity: note
    category: documentation-drift
    summary: "The fast parser may accept files that `yaml.safe_load` rejects"
    location: "src/squadron/core/yaml_file.py:19-26"
  - id: F003
    severity: pass
    category: correctness
    summary: "Callers' exception handling still fits the new reader"
    location: "src/squadron/recipes/recipe.py:267-270"
---

# Review: code — PR #437

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.2675 |

## Findings

### [CONCERN] The error loses the file path when a file has a control character

`yaml.SafeLoader(text)` checks for non-printable characters inside its constructor. With a `str` input, `Reader.__init__` sets `self.name = "<unicode string>"` and calls `check_printable` straight away. A `ReaderError` is therefore raised on line 28, before line 29 assigns `loader.name = str(path)`.

A stray `\x1b` from pasted terminal output in a `system_prompt` is enough to trigger this. The message then reads `in "<unicode string>", position N`.

The old code passed an open file to `safe_load`, so the error named the file. This is a regression at these call sites:
- `src/squadron/review/templates/__init__.py:160`: `load_all_templates` loads every built-in and user template, so the user can't tell which one is broken.
- `src/squadron/pipeline/loader.py:160`: `run` reports `Pipeline '<target>' failed to load: {exc}` with no file path.
- `src/squadron/pipeline/compaction_templates.py:69`: compaction templates lose the path the same way.

`load_recipe` adds the path itself, and `discover_pipelines` (`loader.py:308`) logs it, so neither is affected.

A fix that keeps the offending-line behaviour for other errors:

```python
try:
    loader = yaml.SafeLoader(text)
except yaml.reader.ReaderError as exc:
    exc.name = str(path)
    raise
loader.name = str(path)
return loader.get_single_data()
```

`tests/core/test_yaml_file.py:22-30` covers only a syntax error found after the loader is built. Add a case with a control character that asserts the path appears in the message.

Reviewer: sonnet-high

### [NOTE] The fast parser may accept files that `yaml.safe_load` rejects

The docstring says the value is the one `yaml.safe_load` gives. The fallback only runs when libyaml fails, so a file that libyaml accepts is never checked against PyYAML's own parser.

A tab after a colon (`name:\tfoo`) is one likely difference. PyYAML's `scan_to_next_token` skips only spaces, so it rejects the tab. As far as I know, libyaml accepts it, but I haven't run it to confirm.

Being more lenient is probably fine here. It does mean such a file would load where libyaml is present and fail where it isn't. The comparison test uses only the valid files squadron ships, so it can't detect this. Consider narrowing the docstring to say the two agree for files PyYAML accepts.

Reviewer: sonnet-high

### [PASS] Callers' exception handling still fits the new reader

`load_yaml_file` raises the same families of errors as before: `OSError`, `UnicodeDecodeError` and `yaml.YAMLError`. The handlers in `load_recipe`, `discover_pipelines` and `run.py`'s `_LOAD_ERRORS` still catch them.

Reviewer: sonnet-high

### Run Digest

- Response length: 2977 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 12
- Tokens — prompt / cached / cache write / completion / reasoning: 190134 / 144164 / 45960 / 6877 / not computed
- Duration: 46.3 s
- Cost: $0.27
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
