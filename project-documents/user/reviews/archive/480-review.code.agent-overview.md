---
docType: review
layer: project
reviewType: code
slice: agent-overview
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/480-slice.agent-overview.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: c769c1298f64bf38d7b3e5e8a990d6f6f1892a84
reviewedBlob: 42976b87e8b26a6cb76023b91e07934827285569
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/capabilities.py"
  - "src/squadron/bundled.py"
  - "src/squadron/data/capabilities.toml"
  - "docs/AGENT-OVERVIEW.md"
  - "pyproject.toml"
  - "src/squadron/data/__init__.py"
  - "commands/sq/summary.md"
  - "commands/sq/review.md"
  - "commands/sq/run.md"
  - "commands/sq/monitor.md"
  - "commands/sq/auth.md"
  - "commands/sq/stats.md"
  - "commands/sq/replay.md"
  - "commands/sq/pr.md"
  - "commands/sq/onboard.md"
  - "commands/sq/benchmark.md"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/cli/app.py"
  - "src/squadron/data/pipelines/fix-reviewed.yaml"
  - "project-documents/user/slices/480-slice.agent-overview.md"
  - "src/squadron/pipeline/run_outcome.py"
searches:
  - "grep capabilities\\.toml|AGENT-OVERVIEW|force-include|data_dir in ."
  - "list_files src/squadron/data/**/* in ."
  - "list_files commands/**/*.md in ."
  - "list_files tests/docs/**/*.py in ."
  - "grep get_commands_source|_skill_frontmatter|_FrontmatterProblem|resolve_source|bundled_skill_names|sq-\\{|f\"\\{sub\\}- in ."
  - "grep Multi-agent squadron CLI|startswith\\(\"Run |\\.commands/sq|commands/sq/|first line in ."
  - "grep yaml in /Users/manta/source/repos/manta/squadron/tests/cli/test_install_commands.py"
  - "grep .* in /Users/manta/source/repos/manta/squadron/commands/sq"
  - "grep _BUILTIN|orphaned|exit.*2|cost_cap|split_advised|parent_conflict|not_converging|usage_limit|agent_question in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_outcome.py"
  - "grep \"--diff\"|\"--commit\"|\"--files\"|\"--against\"|\"--max\"|\"--revise-model\"|\"--post\"|\"--dry-run\"|\"--run-id\"|\"--validate\"|\"--decision\"|\"--instructions\"|\"--timeout\"|\"--restore\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep ^description:|^name: in /Users/manta/source/repos/manta/squadron/commands/agents"
  - "grep exit 2|Exit\\(code=2\\)|Exit\\(2\\)|orphaned|implementation lock|checkout lock|acquire_.*lock|is_fix|paused run|isatty in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep merge in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep Exit\\(|CONCERNS|def _exit in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep stats_app\\.command|@stats_app|def stats_|help=.*(outside|standalone) in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep \"P456\"|P4\\b.*slice plan|description: in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep def pipeline_mutates in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep force-include|AGENT-OVERVIEW|sdist|exclude in /Users/manta/source/repos/manta/squadron/.github"
  - "grep What Squadron does in /Users/manta/source/repos/manta/squadron/README.md"
  - "grep load_capabilities|squadron\\.capabilities in /Users/manta/source/repos/manta/squadron/src"
  - "grep _MUTATING_STEP_TYPES\\s*[:=] in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_lock.py"
  - "grep step_type|^  - [a-z-]+: in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep load_capabilities|capabilities\\.py|consumer|sq overview.*render|generat in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep Error|def _extract|OSError|encoding in /Users/manta/source/repos/manta/squadron/tests/docs/test_pr_doc_examples.py"
  - "grep \"--diff\"|--diff main|diff = \"main\"|number.*--diff in /Users/manta/source/repos/manta/squadron/commands/sq/review.md"
turns: 50
promptTokens: 1001776
cachedTokens: 877832
cacheWriteTokens: 123922
completionTokens: 15380
durationSeconds: 92.0
costUsd: 0.739862
runId: run-20261225-p6-714ab5fd
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: consistency-rot
    summary: "The overview page path is defined twice"
    location: "tests/docs/capability_texts.py:129"
  - id: F002
    severity: note
    category: documentation-drift
    summary: "The limit about run lifetime does not hold for `/sq:run`"
    location: "docs/AGENT-OVERVIEW.md:123"
  - id: F003
    severity: pass
    category: other
    summary: "One shared lookup for bundled files, with tests for its edge cases"
    location: "src/squadron/bundled.py:19-32"
---

# Review: code — slice 480

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.7399 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | documentation-drift | CONCERN | src/squadron/data/capabilities.toml:88-92 | The `check-setup` sentence overstates what `/sq:auth` does |

## Findings

### [CONCERN] The overview page path is defined twice

`OVERVIEW_PAGE = "docs/AGENT-OVERVIEW.md"` is defined here and again at `src/squadron/cli/commands/overview.py:11`. `tests/cli/test_overview.py` imports the production constant, while `test_agent_overview_page.py` and `test_capability_texts.py` use the test copy.

If the page moves and only the production constant is updated, the shape and sentence tests would keep checking the old path. Any stale copy left there would pass them. Import the constant from `squadron.cli.commands.overview` in `capability_texts.py`.

Reviewer: sonnet-high

### [NOTE] The limit about run lifetime does not hold for `/sq:run`

The page says "A run dies with its `sq run` process. It then reads `orphaned`". `/sq:run`, which the same page lists, starts its run with `sq run ... --prompt-only` (`commands/sq/run.md:29`). That command prints the first step and returns, and the session carries the run on from there.

The slice design (D6) limits this statement, and the one about paused runs on line 124, to "a plain `sq run`". The page dropped the word "plain".

Reviewer: sonnet-high

### [PASS] One shared lookup for bundled files, with tests for its edge cases

`get_commands_source()` and `_resolve_bundled()` now share `bundled_path()`, and each keeps its own error behaviour. `tests/test_bundled.py` covers:
- the package and repository-root locations, and which one wins
- empty directories
- a file where a directory is expected
- both callers' failure paths

`sq overview` writes the page as bytes and exits 1 with a message on stderr when the page is missing. Both behaviours are tested, and `pyproject.toml:74` ships the page in the wheel.

Reviewer: sonnet-high

### Run Digest

- Response length: 2246 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 50
- Tokens — prompt / cached / cache write / completion / reasoning: 1001776 / 877832 / 123922 / 15380 / not computed
- Duration: 92.0 s
- Cost: $0.74
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
