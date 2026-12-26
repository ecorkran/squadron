---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 436
  url: https://github.com/ecorkran/squadron/pull/436
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, shell.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/436
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: 2f0c5562d240f78a4e57ee1128a033f12f9b87f1
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-436-2407b6ba/scripts/test-hostile-env"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-436-2407b6ba/.github/workflows/ci.yml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-436-2407b6ba/pyproject.toml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-436-2407b6ba/tests/conftest.py"
searches:
  - "grep pytest|xdist in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-436-2407b6ba"
  - "list_files .github/workflows/* in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-436-2407b6ba"
  - "grep \\bin (result|r|res)\\.(output|stdout|stderr)|in (captured|out)\\.(out|err) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-436-2407b6ba/tests/skills"
  - "grep scope\\s*=\\s*\"(session|module)\"|/tmp/|gettempdir|basetemp|bind\\(\\(|port\\s*=\\s*\\d{4} in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-436-2407b6ba/tests"
  - "grep test-hostile-env|pytest-xdist|-n auto|hermetic in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-436-2407b6ba"
  - "list_files **/site-packages/xdist/{dsession,remote,workermanage}.py in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-436-2407b6ba"
  - "grep name = \"(pytest-xdist|execnet|psutil)\" in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-436-2407b6ba/uv.lock"
  - "list_files **/site-packages/xdist/dsession.py in /Users/manta/.cache/uv"
  - "grep deselected in /Users/manta/.cache/uv/archive-v0"
  - "list_files */lib/python3.*/site-packages/pytest_xdist-* in /Users/manta/.cache/uv/archive-v0"
  - "list_files **/pytest_xdist-*/METADATA in /Users/manta/.cache/uv/archive-v0"
  - "grep def worker_workerfinished|def worker_collectreport|shouldfail|workeroutput|def pytest_terminal_summary in /Users/manta/.cache/uv/archive-v0/IQkJyeNZvN_YMpkc/lib/python3.13/site-packages/xdist/dsession.py"
  - "grep deselect in /Users/manta/.cache/uv/archive-v0/k8v6CscoxkmOpM6H/lib/python3.13/site-packages"
  - "grep deselect in /Users/manta/.cache/uv/archive-v0/k8v6CscoxkmOpM6H/lib/python3.13/site-packages/xdist"
  - "grep def pytest_collection\\b|def pytest_runtestloop|def pytest_deselected in /Users/manta/.cache/uv/archive-v0/k8v6CscoxkmOpM6H/lib/python3.13/site-packages/xdist"
  - "grep pytest_deselected|host_cf \\$\\{|hostile-env: host_cf|deselected in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-436-2407b6ba"
  - "grep Nothing was removed in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-436-2407b6ba/src"
  - "grep assert .*(elapsed|latency|duration|monotonic|perf_counter).*<|_BUDGET|_BOUND\\w*\\s*=|timeout=0\\.\\d+ in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-436-2407b6ba/tests"
turns: 23
promptTokens: 353858
cachedTokens: 297694
cacheWriteTokens: 56148
completionTokens: 7307
durationSeconds: 51.2
costUsd: 0.327719
squadronVersion: 0.26.5
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Hermetic script now always reports \"0 deselected\""
    location: "scripts/test-hostile-env:108"
  - id: F002
    severity: note
    category: test-debt
    summary: "Wall-clock load tests now share cores with the rest of the suite"
    location: ".github/workflows/ci.yml:41"
  - id: F003
    severity: pass
    category: test-debt
    summary: "Wrapped-output assertion no longer depends on path length"
    location: "tests/skills/test_cli_skills.py:352"
---

# Review: code — PR #436

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.3277 |

## Findings

### [CONCERN] Hermetic script now always reports "0 deselected"

With `-n auto`, the xdist controller does not collect tests (`DSession.pytest_collection` in `xdist/dsession.py` returns early). Collection and deselection happen in the workers, and nothing in xdist sends the deselected items back. The controller's final summary line therefore has no `N deselected` part.

`scripts/test-hostile-env:113-116` reads that line. The `grep` on line 114 finds nothing, so `|| echo "0 deselected"` takes over, and the script prints `hostile-env: host_cf 0 deselected` however many tests were left out. The exit status is unaffected, so CI stays green and the wrong number is easy to miss.

This count is the script's record of what the hermetic run skipped, and the slice 923 design asks for it (`923-slice.test-suite-machine-state-isolation.md:228`). The `echo` fallback is also a silent default, which the project rules forbid.

To fix it, count the excluded tests in a separate run without `-n`, such as `pytest --collect-only -q -p no:cacheprovider --color=no -m host_cf` under `hostile_env`. Make the script fail if the count cannot be parsed, instead of substituting zero.

Reviewer: sonnet-high

### [NOTE] Wall-clock load tests now share cores with the rest of the suite

Under `-n auto`, the timing assertions in `tests/load/` run while other workers are busy. Examples are `test_grep_timeout.py`, `test_fix_context_blocking.py` and `test_run_outcome_latency.py`. The same applies to line 62 and to `scripts/test-hostile-env:108`.

I have not seen any of them fail. If they become flaky, run `tests/load` as a separate serial step rather than loosening the bounds.

Reviewer: sonnet-high

### [PASS] Wrapped-output assertion no longer depends on path length

The message in `src/squadron/cli/commands/skills.py:158-160` puts two paths before "Nothing was removed", so where the line wraps depends on their length. Collapsing whitespace before matching handles that and still checks the same phrase. The similar message in `install.py:280-282` starts the phrase after an explicit newline, so the paths before it do not shift it.

Reviewer: sonnet-high

### Run Digest

- Response length: 2441 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 23
- Tokens — prompt / cached / cache write / completion / reasoning: 353858 / 297694 / 56148 / 7307 / not computed
- Duration: 51.2 s
- Cost: $0.33
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
