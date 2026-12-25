---
docType: tasks
slice: agent-overview
project: squadron
lld: user/slices/480-slice.agent-overview.md
dependencies: []
projectState: 0.26.2 released; initiative 480 has its architecture, slice plan and
  all five designs; no code of the initiative is written
dateCreated: 20261224
dateUpdated: 20261225
status: complete
turns: 31
promptTokens: 1518068
cachedTokens: 1350360
cacheWriteTokens: 167682
completionTokens: 26324
durationSeconds: 217.9
costUsd: 2.138499
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 2.1384989
    completionTokens: 26324
---

# Tasks: Agent Overview

## Context Summary

- One page tells an agent what squadron is for: `docs/AGENT-OVERVIEW.md`, printed by `sq overview` from any install. One file, `src/squadron/data/capabilities.toml`, holds the sentences for each capability. A test compares the README, the page, the Claude Code commands and the Codex skills with it.
- The slice design (`lld` above) governs; a task that implements a decision cites it (D1–D9). Read that part first. The sentences are in D3's table: copy them, do not reword them.
- No dependencies. Nothing is written at run time, so no task can leave state behind; the checks in Tasks 12 and 13 write only to `mktemp -d` directories.
- Order: shared pieces (1–2; the only change in behavior is D7's rule that an empty directory counts as missing), capability file (3–4), command and skill texts with their comparison (5–6), page (7–8), `sq overview` (9), README (10), docs (11), fresh-agent check (12), validation (13).
- **Decided here, with the design updated to match:**
  - The 100-character limit applies to `does` and to `use_when` (D3).
  - The comparison test grows with the texts: each task that changes a set of texts adds that set to it, so every commit passes (Development Approach).
  - The test that a changed sentence names exactly the right texts comes with the README, the last of the four sets.
- **Decided here, inside the design:**
  - `bundled.py` finds the package through one private function, `_package_root()`, which tests replace to imitate a wheel or a checkout.
  - The page's words are counted as `len(text.split())` over the whole file.
- **Existing tests:** mechanical updates (a moved name, a changed signature, a pinned set, count or text, a patch target) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. Tests named below are examples, not the whole list.
- **Every task** ends with `uv run ruff format`, `uv run ruff check`, `uv run pyright` (zero errors) and the touched area's tests passing.
- Next: slice 481, Run Outcomes for Outside Callers. Slice 483 builds on `load_capabilities()`.

## Task 1 — Find bundled files in one place (`src/squadron/bundled.py`)

- [x] **1.1 Create `bundled_path(relative: str) -> Path | None`** (D7)
  - [x] It looks under the package root, then under the repository root (the package root's `parent.parent`), and returns the first match, a file or a directory
  - [x] An empty directory counts as missing in both places
  - [x] It returns `None` when neither place has it; it never prints or raises for a missing path
  - [x] The module imports nothing else from squadron, so both callers can use it without an import cycle
- [x] **1.2 Test it** in `tests/test_bundled.py`, with `_package_root()` replaced by `tmp_path / "repo" / "src" / "squadron"`. The repository root is then `tmp_path / "repo"`, inside the test's own directory
  - [x] Found in the package; found only at the repository root; in both, where the package wins; in neither
  - [x] An empty package directory falls through to the repository root
  - [x] A file and a directory are each returned
- [x] **1.3 Move `get_commands_source()` onto it** (`cli/commands/install.py`)
  - [x] Same name and signature. `None`, or a path that is not a directory, gives today's message and `typer.Exit(1)`
  - [x] Its own package and repository-root lookups are gone
- [x] **1.4 Move `_resolve_bundled()` onto it** (`skills/resolver.py`)
  - [x] Same name and signature: `metrology/audit.py` and `tests/metrology/test_audit_skill_sync.py` import it, and `tests/cli/test_doctor_checks.py` patches it
  - [x] `None`, or a path that is not a directory, raises `SkillSourceError` with today's message. The unused `importlib.resources` import is removed
- [x] **1.5 Test the two error paths**
  - [x] With nothing bundled, `get_commands_source()` exits 1 and prints its message, and `resolve_source()` on a `bundled` pack raises `SkillSourceError` naming the pack
  - [x] `tests/cli/test_install_commands.py`, `tests/cli/test_doctor_checks.py`, `tests/skills/` and `tests/metrology/test_audit_skill_sync.py` pass with no change to what they assert
  - [x] `grep -rn --include='*.py' 'parent\.parent' src` shows the fallback from the package to the repository root only in `bundled.py` (`benchmark/confinement.py` matches for another reason)

**Commit**: `refactor: find bundled files through one helper`

## Task 2 — Share the skill parser and the twin rule

- [x] **2.1 Make the frontmatter parser public** (`skills/pack_layouts.py`)
  - [x] `_skill_frontmatter()` becomes `read_skill_frontmatter()` and `_FrontmatterProblem` becomes `SkillFrontmatterError`, with behavior and messages unchanged
  - [x] The caller `_skill_dir_problems()` uses the new names
- [x] **2.2 Add the twin rule** to `skills/targets.py`, beside `bundled_skill_names`
  - [x] `agents_twin_name(subdir: str, command: str) -> str` returns `{subdir}-{command}`: `sq` and `review` give `sq-review`
  - [x] `dispatch_skill_name()` in `pack_layouts.py` calls it, since it states the same rule for `sq`
- [x] **2.3 Test both, and drop the copies in the tests**
  - [x] `tests/cli/test_install_commands.py` loses its own `_skill_frontmatter()` and uses `read_skill_frontmatter()`; `_claude_twins()` uses `agents_twin_name()`. What its tests assert does not change
  - [x] `tests/skills/test_targets.py` covers `agents_twin_name()` for `sq` and `analysis`
  - [x] `tests/skills/test_pack_layouts.py` covers `read_skill_frontmatter()` directly on a description folded over several lines and on a file with a leading HTML comment

**Commit**: `refactor(skills): share the skill frontmatter parser and the twin rule`

## Task 3 — The capability file and its loader

- [x] **3.1 Write `src/squadron/data/capabilities.toml`** (D1, D3)
  - [x] Eleven `[[capability]]` tables in D3's order, each with `name`, `does`, `use_when` and `commands`, copied from D3's table
  - [x] Two `[[exempt]]` tables, for `/analysis:tech-debt-audit` and `/analysis:understand`, each with D3's reason
  - [x] A comment at the top says which texts carry the sentences and which test checks them
- [x] **3.2 Write the loader, `src/squadron/capabilities.py`** (D1)
  - [x] `load_capabilities(path: Path | None = None)` reads `data_dir() / "capabilities.toml"` when no path is given, and returns a frozen catalog of capabilities and exempt commands. Lists come back as tuples
  - [x] Pydantic models with unknown keys forbidden. The 100-character limit is one named constant
  - [x] `ValueError` naming the file, and the entry where there is one, for: invalid TOML, an unknown key, a missing key, an empty or blank value, an empty `commands`, a repeated capability name, a command listed twice (in one capability, in two, or in a capability and as exempt), and a `does` or `use_when` over the limit
- [x] **3.3 Test the loader** in `tests/test_capabilities.py`
  - [x] The shipped file loads and has the eleven names of D3
  - [x] Each refusal in 3.2, parametrized, asserting that the message names the file
  - [x] A sentence of exactly 100 characters loads and one of 101 is refused
  - [x] The catalog cannot be changed: assigning to a field raises
  - [x] Changing the catalog in a test means building a copy, so the models support `model_copy(update=...)`

## Task 4 — Every shipped command is accounted for

- [x] **4.1 Create `tests/docs/test_capability_texts.py`** with the coverage checks. They are functions that take the catalog and the commands directory, so tests can call them on made-up input
  - [x] Every `.md` file directly in one of the Claude target's `bundle_subdirs` (`sq` and `analysis`), not in the directories below them such as `analysis/agents/`, is listed as `/{subdir}:{name}` under one capability or is exempt
  - [x] Every listed or exempt Claude Code command has a file, and its Codex twin has a `SKILL.md` in one of the agents target's `bundle_subdirs`
  - [x] Every `sq` entry resolves in the real Click tree (`typer.main.get_command(app)`) to a command, or to a group with `invoke_without_command` set
- [x] **4.2 Test that the checks can fail**, each asserting that the command is named
  - [x] A command file in neither list, once in `sq/` and once in `analysis/`
  - [x] A listed command with no file, and an exempt command with no file
  - [x] An `sq` command that does not exist, and `sq review`, which only prints help. `sq onboard` passes

**Commit**: `feat: add the capability file and its loader`

## Task 5 — Claude Code commands

- [x] **5.1 Write the comparison** in `tests/docs/capability_texts.py` (D4)
  - [x] `find_mismatches()` takes the catalog and the sets of texts to compare, and returns every mismatch with its file, capability and expected sentence. The test joins them into one failure message
  - [x] First set of texts: the Claude Code commands. The first non-blank line of each listed command's file contains the capability's whole `does` sentence
- [x] **5.2 Add the sentence to each command file** (D5): it becomes the first line, then a blank line, then the existing opening line. Nothing else in the file changes and no frontmatter is added
  - [x] `commands/sq/analysis.md`
  - [x] `commands/sq/auth.md`
  - [x] `commands/sq/benchmark.md`
  - [x] `commands/sq/monitor.md`
  - [x] `commands/sq/onboard.md`
  - [x] `commands/sq/pr.md`
  - [x] `commands/sq/replay.md`
  - [x] `commands/sq/review.md`
  - [x] `commands/sq/run.md`
  - [x] `commands/sq/stats.md`
  - [x] `commands/sq/summary.md`
- [x] **5.3 Test it**
  - [x] The eleven shipped files match
  - [x] A made-up command file whose sentence wraps over two lines is a mismatch; one with blank lines before the sentence is not
  - [x] In `tests/cli/test_benchmark_slash_command.py`, the assertion that the file starts with "Run the following command and display the results:" becomes an assertion that the line is present (D5)
    - Changed assertion: `test_the_file_still_just_runs_the_command_with_the_arguments` now checks that the line is present, because D5 puts the sentence first
  - [x] `tests/cli/test_command_gate_text.py`, `test_command_surface.py`, `test_run_md_actions.py` and `test_onboard_surfaces.py` pass unchanged
    - Ran these four with `test_doctor_checks.py` and `test_audit_skill_sync.py`: 118 passed. The branch does not change these files.

**Commit**: `feat: open each Claude Code command with what it does`

## Task 6 — Codex skills

- [x] **6.1 Add the Codex skills to the comparison**: the `description` read by `read_skill_frontmatter()` contains the `does` sentence, after runs of whitespace become one space in both. The skill is found from the listed Claude Code command by `agents_twin_name()`
- [x] **6.2 Put the sentence at the front of each `description`** (D5). Between the sentence and the "Use when" clause, which stays as it is, keep only what is listed here; the rest of today's text repeats the sentence and goes. Only the `description` changes
  - [x] `commands/agents/sq-analysis/SKILL.md`: that it runs a skill from the squadron analysis pack, and that the graph comes from understand-anything
  - [x] `commands/agents/sq-auth/SKILL.md`: that it shows credential and profile status for each provider
  - [x] `commands/agents/sq-benchmark/SKILL.md`: that it builds and samples cases from a project's git history, grades the results, and judges them pairwise with the judge's quoted reasons
  - [x] `commands/agents/sq-monitor/SKILL.md`: that it drops the other findings with a reason and saves a session summary
  - [x] `commands/agents/sq-onboard/SKILL.md`: that it is driven by `sq onboard`
  - [x] `commands/agents/sq-pr/SKILL.md`: nothing; the sentence says it all
  - [x] `commands/agents/sq-replay/SKILL.md`: that it works in a sandbox under each config, judges the first drafts pairwise, and reports quality, cost, time and failure rate
  - [x] `commands/agents/sq-review/SKILL.md`: that it also reviews architecture documents
  - [x] `commands/agents/sq-run/SKILL.md`: that it goes step by step through the prompt-only executor, driving cf operations, dispatches, reviews, checkpoints and commits
  - [x] `commands/agents/sq-stats/SKILL.md`: that it also reports turns, and compares a slice's planned effort with what happened
  - [x] `commands/agents/sq-summary/SKILL.md`: that the summary goes to the clipboard for a manual context reset, and that `--restore` loads a saved one
- [x] **6.3 Test it**
  - [x] The eleven shipped skills match
  - [x] A made-up skill whose description is folded over several YAML lines matches
  - [x] A skill with no usable description is a mismatch naming the file, not an unhandled error
  - [x] The skill tests in `tests/cli/test_install_commands.py` and `tests/skills/` pass

**Commit**: `feat: open each Codex skill description with what it does`

## Task 7 — Share the example parser for documents

- [x] **7.1 Move the helpers** of `tests/docs/test_pr_doc_examples.py` to `tests/docs/doc_examples.py` (D6)
  - [x] The extractor takes the prefixes to collect as an argument. The three documents checked today keep `sq review pr` and `sq pr`
  - [x] The resolver follows a command path of any depth through the Click groups
  - [x] The resolver itself raises an error naming the example, before Click parses anything, in two cases: words left over at a group that are not options, which Click accepts when only parsing (`sq bogus`, `sq onboard bogus`), and a group that needs a subcommand and has none (`sq review`)
  - [x] The parse step, now inside `test_every_example_parses_against_the_real_command`, moves too, as one function that resolves an example, parses it and raises an error naming it. The document tests, 7.2 and Task 8 all call that function
- [x] **7.2 Test the helpers**
  - [x] These fail, naming the example: `sq bogus`, `sq onboard bogus`, `sq review`, `sq run --bogus`
  - [x] These pass: `sq onboard`, and a three-word command with options such as `sq runs wait r1 --timeout 0 --json`
  - [x] The existing tests of the three documents pass, with what they assert unchanged

**Commit**: `test: let the document example check follow any sq command`

## Task 8 — The page (`docs/AGENT-OVERVIEW.md`)

- [x] **8.1 Write the page** (D6): plain Markdown, no frontmatter, at most 1,200 words, absolute GitHub links (`https://github.com/ecorkran/squadron/blob/main/...`), and example commands in `bash` blocks. One `##` section each, in this order
  1. [x] What squadron is
  2. [x] When to use it: one entry per capability with `does`, `use_when` and its commands, as D6 describes
  3. [x] When not to
  4. [x] What you can build
  5. [x] Following a run
  6. [x] Limits
  7. [x] Where to read more
  - [x] It does not repeat the wording of D9's six tasks, and it does not describe a way to start a run in the background, which slice 482 adds
- [x] **8.2 Check each claim against the code before writing it down.** A claim the code contradicts is corrected on the page and in D6
  - [x] One changing pipeline per checkout, exit 2, separate worktrees: `pipeline/run_lock.py` and "Any `sq run` whose pipeline commits" in `docs/PIPELINES.md`
    - Corrected on the page and in D6: the `fix` and `fix-reviewed` pipelines commit but take no run lock, so the claim is limited to phase pipelines
  - [x] A plain run ends with its process and then reads `orphaned`: `pipeline/run_liveness.py`
  - [x] Without a terminal, a paused run of the same work is not mentioned: "Implicit resume detection" in `cli/commands/run.py`
  - [x] Reviews and pipelines cost money or subscription allowance and need a signed-in provider: the opening paragraph and "Connecting providers" in the README, and "Claude Agent SDK usage" in `docs/QUICKSTART.md`
  - [x] CONCERNS exits 0: "Exit codes" in the README
  - [x] Pipelines that take a slice number need Context Forge: the phase step in `docs/PIPELINES.md`
  - [x] Merge after review unless `-p merge=false`: the `merge` parameter in `data/pipelines/P6.yaml`, `P56.yaml` and `P456.yaml`
  - [x] Nothing is posted without `--post`: `cli/commands/review_pr.py`
  - [x] `bash` is not sandboxed: the warning in the README
  - [x] An agent inside a run does not review its own work: the notice in `pipeline/step_notice.py`
  - [x] A chosen `--run-id`, a status check with `--timeout 0 --json`, and resuming a failed or orphaned run: "Launching from another program" and the outcome tables in `docs/PIPELINES.md`
  - [x] What each `checkpoint.kind` asks for, including `--decision accept`, `split_advised` and `resets_at`: `CheckpointKind` in `pipeline/run_outcome.py`, and "runs wait" in `docs/COMMANDS.md`
  - [x] A `cost_cap` failure, which is a `failure.kind` and not a checkpoint: `FailureKind` in `pipeline/failure_kind.py`
  - [x] What `P4`, `P5`, `P6` and `P456` start from and produce: their files in `data/pipelines/`
- [x] **8.3 Test it**
  - [x] The page joins the comparison: every `does` and every `use_when` sentence, after runs of whitespace become one space
  - [x] `tests/docs/test_agent_overview_page.py`: no frontmatter; the seven `##` sections in order; at most 1,200 words; every Markdown link is absolute; every command in the capability file appears on the page
  - [x] Every `sq` line in the page's `bash` blocks parses with Task 7's helpers, and at least one is found

**Commit**: `docs: add the overview page for agents`

## Task 9 — `sq overview`

- [x] **9.1 Ship the page in the wheel**: add `"docs/AGENT-OVERVIEW.md" = "squadron/docs/AGENT-OVERVIEW.md"` under `[tool.hatch.build.targets.wheel.force-include]` in `pyproject.toml`
- [x] **9.2 Add the command** in `cli/commands/overview.py` (D7)
  - [x] It finds the page with `bundled_path()`, reads it as bytes and writes them to `sys.stdout.buffer`. It takes no options
  - [x] A missing page prints an error on stderr and exits 1, with nothing on stdout
  - [x] In `cli/app.py`, `overview` is registered before `run`, so it heads the command list
- [x] **9.3 Write the top-level help once** (D7)
  - [x] One text, passed as `Typer(help=...)`. The callback's docstring goes; a plain comment may say why
  - [x] It has one sentence on what squadron does, then a second paragraph that begins "AI agents: run `sq overview`", so that the command stays on one line in an 80-column terminal
- [x] **9.4 Test it** in `tests/cli/test_overview.py`
  - [x] `sq overview` through the test runner prints exactly the bytes of `docs/AGENT-OVERVIEW.md`, with exit 0
  - [x] The same bytes from a real process with its output piped, at a terminal width of 40
  - [x] With the page missing: exit 1, a message on stderr, nothing on stdout
  - [x] `sq --help` contains `sq overview` once the output's whitespace is collapsed, and `overview` is the first command listed
  - [x] The wheel entry in `pyproject.toml` names a file that exists
- [x] **9.5 Check a real wheel**: run step 1 of the design's Verification Walkthrough
  - [x] It prints `exit 0`, then `same`
    - Ran step 1 on a fresh wheel build (`uv build --wheel`, then `uvx --isolated`): `exit 0`, then `same`.

**Commit**: `feat: add sq overview`

## Task 10 — The README

- [x] **10.1 Link the page** (D8): one line directly under the opening paragraph, above the first code block, links to `docs/AGENT-OVERVIEW.md` and names `sq overview`
- [x] **10.2 Update `## What Squadron does`** (D8)
  - [x] The paragraphs on reviews, pipelines and handoffs each open, after the bold label, with the `does` sentence of `review-work`, `run-pipeline` and `hand-off-session`. What only repeats the sentence is trimmed
  - [x] The line "It also opens and reviews pull requests..." becomes a list of the other eight capabilities, each with its `does` sentence. The fact that squadron installs skill packs is kept in one line
  - [x] The paragraphs on accounts and on the same commands everywhere are unchanged
- [x] **10.3 Test it**
  - [x] The README's section joins the comparison: every `does` sentence, searched only between that heading and the next `##`. A missing section is a mismatch, not a pass
  - [x] The link to the page comes before the README's first code block
  - [x] With the `review-work` `does` sentence changed in a copy of the catalog, the comparison names exactly `README.md`, `docs/AGENT-OVERVIEW.md`, `commands/sq/review.md` and `commands/agents/sq-review/SKILL.md`
  - [x] With its `use_when` changed instead, it names only `docs/AGENT-OVERVIEW.md`
  - [x] The existing README tests pass, such as the ones in `tests/docs/` and `tests/cli/test_install_commands.py`

**Commit**: `docs: describe each capability in the README and link the agent page`

## Task 11 — Command reference and changelog

- [x] **11.1 `docs/COMMANDS.md`**: an `## overview` section above `## review`: what it prints, that it takes no options, exit 1 when the page is missing, and an example
- [x] **11.2 `CHANGELOG.md`**, under `[Unreleased]`
  - [x] Added: `sq overview` and the page for agents
  - [x] Changed: each `/sq:` command and Codex skill now opens with what it does. Installed copies get the new text with `sq install-commands`, and Codex skills with `sq install-commands --ide codex`

**Commit**: `docs: add sq overview to the command reference and changelog`

## Task 12 — The fresh-agent check (D9)

- [x] **12.1 Run step 5 of the Verification Walkthrough** from the repository root and compare the six answers with D9's table
  - [x] All six are accepted answers. Extra flags are fine
  - [x] Every run, including the ones that missed, is recorded below step 5 in the slice design with its date and its six answers
    - Ran step 5 once, on 20261225 with haiku: 6 of 6 accepted, no misses. The answers are below step 5 in the design.

  On a miss, correct the page and run the check again. Do not copy the task's wording into the page, and do not change the task or the accepted answer. If a capability sentence is what misled, change it in `capabilities.toml`, in D3's table and in every text the comparison names. After any change, run `uv run pytest tests/docs tests/test_capabilities.py tests/cli/test_overview.py` before the next check. `CHECK DID NOT RUN` is a failed page or model call: fix the cause and record nothing.

**Commit**: `docs: record the fresh-agent check of the overview page`

## Task 13 — Validation

- [x] **13.1 Full checks**: `uv run ruff format --check`, `uv run ruff check`, `uv run pyright` and `uv run pytest` are clean, and `cf validate frontmatter` passes
  - Ran ruff format --check (1698 files already formatted), ruff check (all checks passed), pyright (0 errors), cf validate frontmatter (934 files, no inconsistencies). `uv run pytest` ran once, at ee37f865: 13611 passed, 9 skipped. Only documents changed after it.
- [x] **13.2 Run the rest of the Verification Walkthrough** and replace the draft's expected output with the real output
  - [x] Step 1, again: the page may have changed since Task 9
    - Ran step 1 again: wheel built, `sq overview` from it matched `docs/AGENT-OVERVIEW.md` (`exit 0`, `same`).
  - [x] Step 2: the help line names `sq overview`
    - Ran `uv run sq --help | grep "sq overview"`: the AI-agents line printed, `grep` exit 0.
  - [x] Step 3: all pass
    - Not run alone. The single touched-area run (`tests/docs`, `tests/test_capabilities.py`, `tests/test_bundled.py`, `tests/cli/test_overview.py`, `tests/cli/test_install_commands.py`, `tests/cli/test_benchmark_slash_command.py`, `tests/skills`) gave 347 passed, none failed. `tests/docs/test_capability_texts.py` is in it and collects 27 tests.
  - [x] Step 4: Claude Code lists 11 different descriptions, each its capability's whole sentence
    - Ran step 4: `sq install-commands` into a temp directory (`exit 0`), then the SDK listing printed 11 `sq:` descriptions, each the capability's whole sentence.
  - [x] The design no longer calls the walkthrough a draft
- [x] **13.3 Read the design's Success Criteria** and confirm that each was met by the task that covers it. Note any difference in the design
  - Compared each criterion with the diff and the results above: all are met, with no difference to note.
- [x] **13.4 Write the DEVLOG entry**
  - Decided: `cf check --fix` also set the 380 architecture to `complete`, although its plan has two unfinished slices. That change was reverted; it is not part of this slice

**Commit**: `docs: close slice 480 validation and walkthrough`
