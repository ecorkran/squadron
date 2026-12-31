---
name: release
description: Cut a squadron release — verify cf state, merge the slice, bump version, update CHANGELOG/DEVLOG, tag, push, then watch CI and PyPI until the publish lands. Use when the user says "release", "cut a release", "ship it", or "bump and tag".
---

# Release squadron

Run from the repo root. A failed command ends this attempt: never skip it or force past it. Get the actual error. If a local, reversible command fixes it, fix it and start the release again from step 1; otherwise report the error and stop.

## 1. Check cf state

Run `cf next`. If what it reports unfinished belongs to the work this release ships (its review has not passed, its tasks are unchecked, its check fails), finish it as the process says, then continue. If it belongs to other work, name it in the report and continue.

## 2. Merge

Read the target with `cf config get git.integration_branch` (empty means `main`). If the current branch is a slice branch not yet merged into the target, follow the merge steps in CLAUDE.md (Git Rules). If already on the target with the work merged, skip this.

## 3. Pick the version

The working tree must be clean before continuing; if it isn't, stop and show `git status`.

Current version is `version` in `pyproject.toml`. Read `## [Unreleased]` in CHANGELOG.md:

- **Patch** is the default: fixes, refinements, and new flags, options, parameters, config keys or checks. A non-empty changelog, or entries under `### Added`, does not make a release minor.
- **Minor** only for a new user-facing feature or a significant new AI capability.
- **Major** only when the user explicitly asks for it.

Pick the bump yourself, state the version and the reason in one line, and proceed. Never stop to ask the user to confirm a version number.

## 4. Bump and document

1. Set `version` in `pyproject.toml`, then run `uv lock` so `uv.lock` picks it up.
2. CHANGELOG.md: insert `## [X.Y.Z] - YYYYMMDD` directly under `## [Unreleased]`, so the unreleased entries now sit under the new version and `[Unreleased]` is empty. Entries stay short and user-facing.
3. DEVLOG.md: under today's `## YYYYMMDD` heading (create it at the top if missing), add at the top:
   ```
   ### Release X.Y.Z

   - **Contents:** <slices and fixes included, with issue numbers>
   ```
   Update `dateUpdated` in the frontmatter.
4. docs/CHEATSHEET.html: if this release adds something most users would reach for, add it. It must still print on one page. A test catches commands and options that no longer exist, but not new ones.
5. Run `ruff format`, `ruff check`, `pyright`, and the test suite (`uv run scripts/test-parallel`). Any failure stops the release; CI would block the publish anyway. These only check: if formatting or lint fails, stop, fix it in its own commit, and start the release again.
6. Commit: `package: bump version to X.Y.Z`.

## 5. Delete a failed release's tag

A tag whose CI failed before publishing is replaced by this release, so remove it before tagging. Check the tag for the version you started from, with `gh run list --workflow ci.yml --branch vA.B.C --json status,conclusion`. Skip this step if the tag does not exist or its run succeeded. If its run is still going, wait for it with the loop from step 7, then apply this step to the result.

If its run failed or was cancelled, check PyPI first with `curl -sf https://pypi.org/pypi/squadron-ai/A.B.C/json`:

- Published (the command returns): keep the tag.
- Not found (HTTP 404): delete it on the remote and locally. Invoking this skill is the user's request to delete it.

  ```
  git push origin --delete refs/tags/vA.B.C
  git tag -d vA.B.C
  ```

- Any other error from the check: stop. It does not show the version is missing.

## 6. Tag and push

Invoking this skill is the user's request to push.

```
git tag -a vX.Y.Z -m "vX.Y.Z"
git push
git push origin vX.Y.Z   # only the release tag; never --tags (local squash-backup tags must stay local)
```

## 7. Watch CI and PyPI

The `publish` job in `.github/workflows/ci.yml` runs only on the tag and needs `lint`, `test` and `newest-libraries` to pass. The last runs the suite with the newest libraries `pyproject.toml` allows, which is what a new install gets. A red one of the three means nothing publishes, silently. A tag alone is not a release: it is not done until PyPI shows the new version.

Start a loop via the `loop` skill with a 5 minute interval and this check:

1. `gh run list --workflow ci.yml --branch vX.Y.Z --json databaseId,status,conclusion,headSha` — match `headSha` to the tagged commit. (`--commit` is unreliable right after a push.)
2. Still running: report status and wait for the next tick.
3. Failed: pull the failing job log (`gh run view <id> --log-failed`), report the actual error, stop the loop.
4. Passed: confirm `curl -sf https://pypi.org/pypi/squadron-ai/X.Y.Z/json` returns. If yes, report "X.Y.Z live on PyPI" and stop the loop. If not yet, wait for the next tick.

Always stop the loop yourself when it resolves either way.

## 8. Summarize

After the publish is confirmed live on PyPI, run `/sq:summary` (no arguments) via the Skill tool to save a context summary. Skip this if the release failed.
