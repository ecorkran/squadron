---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 439
  url: https://github.com/ecorkran/squadron/pull/439
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, shell.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/439
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: a1f23717145296c7b130235ce647a1041ae80875
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-439-db471906/scripts/test-hostile-env"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-439-db471906/tests/conftest.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-439-db471906/scripts/test-parallel"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-439-db471906/.github/workflows/ci.yml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-439-db471906/.github/actions/setup/action.yml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-439-db471906/pyproject.toml"
searches:
  - "list_files .github/**/* in ."
  - "grep shard|test-parallel|test-hostile-env|UV_PYTHON|python-version|newest-libraries in ."
  - "list_files scripts/* in ."
  - "grep parametrize\\(.*(set\\(|frozenset|\\.keys\\(\\)|glob|listdir|iterdir|uuid|random|time\\.|tmp|os\\.getcwd|Path\\.home|__file__) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-439-db471906/tests"
  - "grep pytest_collection_modifyitems|pytest_addoption|pytest_generate_tests|xdist_group|pytest\\.mark\\.(order|dependency) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-439-db471906/tests"
  - "grep .* in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-439-db471906/.python-version"
  - "grep requires-python|Programming Language in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-439-db471906/pyproject.toml"
  - "grep mark\\.timing|mark\\.locked_versions in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-439-db471906/tests"
  - "list_files **/conftest.py in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-439-db471906/tests"
  - "grep CI|shard|test-parallel|hostile in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-439-db471906/README.md"
  - "list_files .venv/lib/*/site-packages/xdist/remote.py in ."
  - "list_files **/site-packages/xdist/remote.py in /Users/manta/.cache/uv"
  - "list_files source/repos/**/squadron/.venv/lib/*/site-packages/xdist/remote.py in /Users/manta"
  - "grep loadgroup|_nodeid|pytest_collection_modifyitems|pytest_deselected in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/xdist/remote.py"
  - "grep name = \"pytest-xdist\" in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-439-db471906/uv.lock"
  - "list_files source/repos/manta/squadron/.venv/lib/python3.13/site-packages/pytest_xdist* in /Users/manta"
  - "grep UV_PYTHON|SCRUBBED_ENV in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-439-db471906/tests/_hermetic.py"
  - "list_files **/pytest_xdist*/METADATA in /Users/manta/source/repos/manta/squadron/.venv/lib"
  - "list_files **/xdist/_version.py in /Users/manta/source/repos/manta/squadron/.venv/lib"
turns: 26
promptTokens: 306758
cachedTokens: 265549
cacheWriteTokens: 41193
completionTokens: 10173
durationSeconds: 79.4
costUsd: 0.29351
squadronVersion: 0.26.5
findings:
  - id: F001
    severity: note
    category: consistency-rot
    summary: "The `publish` job still asks for a Python that `.python-version` overrides"
    location: ".github/workflows/ci.yml:99"
  - id: F002
    severity: pass
    category: correctness
    summary: "Every test lands in exactly one shard"
    location: "tests/_sharding.py:20-30"
  - id: F003
    severity: pass
    category: correctness
    summary: "The hostile-environment script forwards the shard correctly"
    location: "scripts/test-hostile-env:17-22"
---

# Review: code — PR #439

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.2935 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | tests/conftest.py:29-40 | The `--shard` hook that drops tests has no test |

## Findings

### [NOTE] The `publish` job still asks for a Python that `.python-version` overrides

`publish` runs `uv python install 3.12`, then `uv sync` and `uv build` without setting `UV_PYTHON`. `.python-version` says 3.13, so the job builds on 3.13. This is the override the PR fixes for the test jobs.

The effect is probably nil, since the package appears to be pure Python. The line is still misleading. You could remove it or set `UV_PYTHON`.

The `hermetic` job (`.github/workflows/ci.yml:87`) asks for 3.13, which matches the file today.

Reviewer: sonnet-high

### [PASS] Every test lands in exactly one shard

- **Partition:** `crc32 % count == index - 1` matches exactly one index for any id. It does not depend on Python's per-process hash seed.
- **Validation:** `parse_shard` rejects index 0, an index above the count, a zero count and malformed text.
- **xdist:** the locally installed pytest-xdist 3.9.0, the version in `uv.lock`, sends `xdist_group` names separately and leaves node ids alone.

The split does assume that test ids are the same on both machines. xdist only checks this between workers on one machine. I found no machine-dependent ids in a targeted search, though it was not exhaustive.

Reviewer: sonnet-high

### [PASS] The hostile-environment script forwards the shard correctly

- `${shard[@]+"${shard[@]}"}` at line 120 expands safely under `set -u` when the array is empty, including on older bash.
- A `--shard` with no value fails with a clear message.
- The deselected count at lines 114-116 ignores the shard, so it still reports only what the marker expression excluded.

Reviewer: sonnet-high

### Run Digest

- Response length: 2119 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 26
- Tokens — prompt / cached / cache write / completion / reasoning: 306758 / 265549 / 41193 / 10173 / not computed
- Duration: 79.4 s
- Cost: $0.29
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
