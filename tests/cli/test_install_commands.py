"""Tests for install-commands and uninstall-commands CLI commands."""

from __future__ import annotations

import re
import shutil
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands import install as install_module
from squadron.cli.commands.install import get_commands_source
from squadron.pipeline.pause_kind import CheckpointKind
from squadron.skills.pack_layouts import read_skill_frontmatter
from squadron.skills.targets import DELIVERIES, CommandTarget, agents_twin_name

runner = CliRunner()

EXPECTED_FILES = {
    "analysis.md",
    "auth.md",
    "benchmark.md",
    "monitor.md",
    "onboard.md",
    "overview.md",
    "pr.md",
    "replay.md",
    "review.md",
    "run.md",
    "stats.md",
    "summary.md",
}


def _receipts_dir(target: Path) -> Path:
    """Receipts location for a test, beside *target* and named after it.

    Named after it because *target* may be ``tmp_path`` itself, whose parent all tests share.

    Never the real ``~/.config/squadron/receipts``: these tests install and uninstall
    for real, and a receipt written to the user's actual directory would make the next
    real ``sq uninstall-commands`` delete files this test invented.
    """
    return target.parent / f"{target.name}-receipts"


def _install(runner_: CliRunner, target: Path) -> object:
    return runner_.invoke(
        app,
        [
            "install-commands",
            "--target",
            str(target),
            "--receipts-dir",
            str(_receipts_dir(target)),
        ],
    )


def _uninstall(runner_: CliRunner, target: Path) -> object:
    return runner_.invoke(
        app,
        [
            "uninstall-commands",
            "--target",
            str(target),
            "--receipts-dir",
            str(_receipts_dir(target)),
        ],
    )


def test_install_copies_files(tmp_path: Path) -> None:
    """Install copies every command file to the target directory."""
    result = _install(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    sq_dir = tmp_path / "sq"
    assert sq_dir.is_dir()
    installed = {f.name for f in sq_dir.iterdir()}
    assert installed == EXPECTED_FILES


def test_install_creates_directories(tmp_path: Path) -> None:
    """Install creates target and subdirectories if they don't exist."""
    deep_target = tmp_path / "a" / "b" / "c"
    result = _install(runner, deep_target)
    assert result.exit_code == 0  # type: ignore[attr-defined]
    assert (deep_target / "sq").is_dir()
    assert len(list((deep_target / "sq").glob("*.md"))) == len(EXPECTED_FILES)


def test_install_overwrites_existing(tmp_path: Path) -> None:
    """Install overwrites existing files."""
    sq_dir = tmp_path / "sq"
    sq_dir.mkdir(parents=True)
    (sq_dir / "review.md").write_text("old content")

    result = _install(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    content = (sq_dir / "review.md").read_text()
    assert content != "old content"
    assert "sq review" in content


def test_uninstall_removes_sq_directory(tmp_path: Path) -> None:
    """Uninstall removes the sq/ directory and its contents."""
    # First install
    _install(runner, tmp_path)
    assert (tmp_path / "sq").is_dir()

    # Then uninstall
    result = _uninstall(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]
    assert not (tmp_path / "sq").exists()


def test_uninstall_preserves_other_files(tmp_path: Path) -> None:
    """Uninstall only removes sq/, not other files in the target."""
    # Install commands
    _install(runner, tmp_path)

    # Add a non-sq file
    (tmp_path / "other-command.md").write_text("keep me")

    # Uninstall
    result = _uninstall(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]
    assert not (tmp_path / "sq").exists()
    assert (tmp_path / "other-command.md").read_text() == "keep me"


def test_uninstall_graceful_when_nothing_installed(tmp_path: Path) -> None:
    """Uninstall reports gracefully when nothing is installed."""
    result = _uninstall(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]
    assert "Nothing to remove" in result.output  # type: ignore[attr-defined]


def test_target_flag_overrides_default(tmp_path: Path) -> None:
    """--target flag directs installation to a custom path."""
    custom = tmp_path / "custom-location"
    result = _install(runner, custom)
    assert result.exit_code == 0  # type: ignore[attr-defined]
    assert (custom / "sq").is_dir()
    assert len(list((custom / "sq").glob("*.md"))) == len(EXPECTED_FILES)


def test_get_commands_source_returns_valid_dir() -> None:
    """get_commands_source returns a directory with sq/ subdirectory."""
    source = get_commands_source()
    assert source.is_dir()
    assert (source / "sq").is_dir()
    assert len(list((source / "sq").glob("*.md"))) == len(EXPECTED_FILES)


# ---------------------------------------------------------------------------
# T14: Source file verification
# ---------------------------------------------------------------------------

EXPECTED_COMMANDS = {
    "analysis.md": "/sq:analysis",
    "review.md": "sq review",
    "auth.md": "sq auth",
    "run.md": "/sq:run",
    "summary.md": "sq _summary-instructions",
    "pr.md": "sq pr",
    "stats.md": "sq stats",
    "replay.md": "sq replay",
    "benchmark.md": "sq benchmark",
}


def test_all_command_files_exist_in_source() -> None:
    """Every expected command file exists in commands/sq/."""
    source = get_commands_source()
    sq_dir = source / "sq"
    for filename in EXPECTED_COMMANDS:
        assert (sq_dir / filename).is_file(), f"Missing: {filename}"


def test_command_files_are_nonempty() -> None:
    """Each command file is non-empty."""
    source = get_commands_source()
    sq_dir = source / "sq"
    for filename in EXPECTED_COMMANDS:
        content = (sq_dir / filename).read_text()
        assert len(content.strip()) > 0, f"Empty: {filename}"


def test_command_files_reference_correct_subcommand() -> None:
    """Each command file references its expected sq subcommand."""
    source = get_commands_source()
    sq_dir = source / "sq"
    for filename, expected_cmd in EXPECTED_COMMANDS.items():
        content = (sq_dir / filename).read_text()
        assert expected_cmd in content, f"{filename} missing reference to '{expected_cmd}'"


# ---------------------------------------------------------------------------
# Slice 918 Part 3: receipt-based install/uninstall (#65 finding 1)
# ---------------------------------------------------------------------------
#
# The bug these cover: install unlinked every *.md it did not recognize from any
# subdirectory it touched, and uninstall rmtree'd only sq/. Both mistakes come from the
# same missing fact — nothing recorded which files squadron had written, so the code
# inferred ownership from presence in a directory it shares with the user.
#
# The old suite never exercised a non-sq subdirectory, which is why the bug shipped
# despite the suite being green. The bundle ships analysis/ as well as sq/.


def _receipt_path(target: Path) -> Path:
    return _receipts_dir(target) / "squadron-commands.toml"


def test_install_writes_a_receipt_naming_every_file(tmp_path: Path) -> None:
    result = _install(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    import tomllib

    with open(_receipt_path(tmp_path), "rb") as fh:
        receipt = tomllib.load(fh)

    written = set(receipt["files_written"])
    on_disk = {str(path.relative_to(tmp_path)) for path in tmp_path.rglob("*.md") if path.is_file()}
    assert written == on_disk
    # Spans every subdirectory, not just sq/ — the receipt is what makes uninstall
    # symmetric with install.
    assert any(name.startswith("analysis/") for name in written)
    assert any(name.startswith("sq/") for name in written)


def test_user_file_in_shared_subdirectory_survives_install(tmp_path: Path) -> None:
    """Issue #65 finding 1, stated directly.

    ``analysis/`` is squadron's *and* the user's. A file there that squadron never
    wrote is not stale — it is someone else's work.
    """
    analysis = tmp_path / "analysis"
    analysis.mkdir(parents=True)
    mine = analysis / "mine.md"
    mine.write_text("my own command")

    result = _install(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert mine.exists(), "install deleted a user file it never wrote"
    assert mine.read_text() == "my own command"


def test_user_file_in_shared_subdirectory_survives_uninstall(tmp_path: Path) -> None:
    _install(runner, tmp_path)
    mine = tmp_path / "analysis" / "mine.md"
    mine.write_text("my own command")

    result = _uninstall(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert mine.read_text() == "my own command"
    # The directory stays because it is not empty — never rmtree'd out from under a
    # file squadron does not own.
    assert mine.parent.is_dir()


def test_uninstall_removes_every_subdirectory_squadron_installed(tmp_path: Path) -> None:
    """The old uninstall rmtree'd sq/ alone, orphaning analysis/ forever."""
    _install(runner, tmp_path)
    assert (tmp_path / "analysis").is_dir()
    assert (tmp_path / "sq").is_dir()

    result = _uninstall(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert not (tmp_path / "sq").exists()
    assert not (tmp_path / "analysis").exists()
    assert not _receipt_path(tmp_path).exists(), "receipt outlived the uninstall"


def test_squadron_files_are_refreshed_on_reinstall(tmp_path: Path) -> None:
    _install(runner, tmp_path)
    stale = tmp_path / "sq" / "review.md"
    stale.write_text("edited by hand")

    result = _install(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert stale.read_text() != "edited by hand"


def test_two_consecutive_installs_are_idempotent(tmp_path: Path) -> None:
    _install(runner, tmp_path)
    first = {str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*.md")}

    result = _install(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    second = {str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*.md")}
    assert first == second
    # Nothing was stale, so nothing is reported removed.
    assert "stale" not in result.output  # type: ignore[attr-defined]


def test_stale_squadron_file_is_removed_and_reported(tmp_path: Path) -> None:
    """A file the previous receipt names and this bundle no longer ships.

    This is the one deletion install is still entitled to make, and it stays visible in
    the output — the fix narrows what may be deleted, it does not stop reporting it.
    """
    _install(runner, tmp_path)
    retired = tmp_path / "sq" / "retired.md"
    retired.write_text("shipped by an older squadron")

    import tomllib

    import tomli_w

    with open(_receipt_path(tmp_path), "rb") as fh:
        receipt = tomllib.load(fh)
    receipt["files_written"].append("sq/retired.md")
    with open(_receipt_path(tmp_path), "wb") as fh:
        tomli_w.dump(receipt, fh)

    result = _install(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert not retired.exists()
    assert "retired.md" in result.output  # type: ignore[attr-defined]


def test_receipt_entry_for_an_already_deleted_file_is_not_an_error(tmp_path: Path) -> None:
    """The desired end state is "absent", and it already holds."""
    _install(runner, tmp_path)

    import tomllib

    import tomli_w

    with open(_receipt_path(tmp_path), "rb") as fh:
        receipt = tomllib.load(fh)
    receipt["files_written"].append("sq/never-existed.md")
    with open(_receipt_path(tmp_path), "wb") as fh:
        tomli_w.dump(receipt, fh)

    result = _install(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    uninstalled = _uninstall(runner, tmp_path)
    assert uninstalled.exit_code == 0  # type: ignore[attr-defined]


def test_uninstall_skips_a_receipt_entry_that_escapes_via_traversal(tmp_path: Path) -> None:
    """A `../`-prefixed entry must not delete anything outside the destination.

    Guards issue #129: the receipt is user-editable, so a hand-edit or a
    corrupted entry should be skipped and reported, not followed outside
    the install destination the way the sibling rmdir loop already refuses to.
    """
    _install(runner, tmp_path)
    escapee = tmp_path.parent / "escaped-by-traversal.md"
    escapee.write_text("must survive uninstall")

    import tomllib

    import tomli_w

    with open(_receipt_path(tmp_path), "rb") as fh:
        receipt = tomllib.load(fh)
    receipt["files_written"].append(f"../{escapee.name}")
    with open(_receipt_path(tmp_path), "wb") as fh:
        tomli_w.dump(receipt, fh)

    result = _uninstall(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert escapee.exists()
    assert escapee.read_text() == "must survive uninstall"


def test_uninstall_skips_a_receipt_entry_that_is_an_absolute_path(tmp_path: Path) -> None:
    """An absolute entry discards the destination on join; must still be refused."""
    _install(runner, tmp_path)
    escapee = tmp_path.parent / "escaped-by-absolute-path.md"
    escapee.write_text("must survive uninstall")

    import tomllib

    import tomli_w

    with open(_receipt_path(tmp_path), "rb") as fh:
        receipt = tomllib.load(fh)
    receipt["files_written"].append(str(escapee))
    with open(_receipt_path(tmp_path), "wb") as fh:
        tomli_w.dump(receipt, fh)

    result = _uninstall(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert escapee.exists()
    assert escapee.read_text() == "must survive uninstall"


def test_install_over_a_pre_receipt_installation_deletes_nothing(tmp_path: Path) -> None:
    """Files present, no receipt — squadron cannot tell its own from the user's.

    Upgrading into the receipt mechanism must not begin by destroying whatever the
    previous version left behind.
    """
    _install(runner, tmp_path)
    _receipt_path(tmp_path).unlink()
    survivor = tmp_path / "sq" / "from-an-older-version.md"
    survivor.write_text("installed before receipts existed")

    result = _install(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert survivor.read_text() == "installed before receipts existed"


def test_uninstall_without_a_receipt_removes_nothing_and_says_so(tmp_path: Path) -> None:
    _install(runner, tmp_path)
    _receipt_path(tmp_path).unlink()

    result = _uninstall(runner, tmp_path)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert "no install receipt" in result.output.lower()  # type: ignore[attr-defined]
    assert (tmp_path / "sq").is_dir()
    assert (tmp_path / "analysis").is_dir()


def test_agents_tree_is_not_installed_for_claude(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The Claude install takes only the subdirectories its delivery names.

    Before the delivery table, the installer walked every directory under the bundle,
    which would have swept ``commands/agents/`` into ``~/.claude/commands/`` the moment
    that tree was added (D8).
    """
    bundle = tmp_path / "bundle"
    for sub, name in (("sq", "review.md"), ("analysis", "understand.md")):
        (bundle / sub).mkdir(parents=True)
        (bundle / sub / name).write_text("claude command")
    skill = bundle / "agents" / "sq-review"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("agents skill")

    monkeypatch.setattr("squadron.cli.commands.install.get_commands_source", lambda: bundle)
    target = tmp_path / "target"
    result = _install(runner, target)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert (target / "sq" / "review.md").exists()
    assert (target / "analysis" / "understand.md").exists()
    assert not (target / "agents").exists()
    assert not (target / "sq-review").exists()

    import tomllib

    receipt = tomllib.loads(_receipt_path(target).read_text())
    assert receipt["files_written"] == ["sq/review.md", "analysis/understand.md"]


# ---------------------------------------------------------------------------
# Slice 925: the agents asset tree must not drift from the Claude tree
# ---------------------------------------------------------------------------
#
# The two trees are authored separately by necessity — Codex performs no argument
# substitution, so an agents skill cannot be generated from its Claude twin (D3).
# Separately authored means they can silently diverge: a command added to
# commands/sq/ simply never appears for Codex users. These tests are the only thing
# that makes that divergence loud.

SKILL_NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def _agents_roots() -> list[Path]:
    """Every bundle subdirectory holding agents skills (D4: a pack keeps its own).

    Resolved through the module rather than the name imported at the top of this
    file, so the teeth test below can point the tree elsewhere with monkeypatch.
    """
    source = install_module.get_commands_source()  # type: ignore[attr-defined]
    return [source / sub for sub in DELIVERIES[CommandTarget.AGENTS].bundle_subdirs]


def _agents_skill_dirs() -> list[Path]:
    return sorted(
        (d for root in _agents_roots() if root.is_dir() for d in root.iterdir() if d.is_dir()),
        key=lambda d: d.name,
    )


def _agents_skill(skill_name: str) -> Path:
    """The skill's directory in whichever bundle subdirectory ships it."""
    for root in _agents_roots():
        if (root / skill_name).is_dir():
            return root / skill_name
    return _agents_roots()[0] / skill_name


def _claude_twins() -> list[tuple[str, Path]]:
    """Every Claude command file, paired with the agents skill name it requires."""
    source = install_module.get_commands_source()  # type: ignore[attr-defined]
    pairs: list[tuple[str, Path]] = []
    for sub in DELIVERIES[CommandTarget.CLAUDE].bundle_subdirs:
        for md_file in sorted((source / sub).glob("*.md")):
            pairs.append((agents_twin_name(sub, md_file.stem), md_file))
    return pairs


def test_every_claude_command_has_an_agents_twin() -> None:
    for skill_name, claude_file in _claude_twins():
        expected = _agents_skill(skill_name) / "SKILL.md"
        assert expected.is_file(), (
            f"{claude_file} has no agents twin — expected {expected}. "
            f"Every command in the Claude tree must be authored for the agents tree too."
        )


def test_every_agents_skill_has_a_claude_twin() -> None:
    required = {name for name, _ in _claude_twins()}
    for skill_dir in _agents_skill_dirs():
        assert skill_dir.name in required, (
            f"{skill_dir} has no Claude twin. Either add the Claude command or remove "
            f"this skill — the two trees are a bijection."
        )


def test_agents_skill_name_matches_its_directory() -> None:
    for skill_dir in _agents_skill_dirs():
        frontmatter = read_skill_frontmatter(skill_dir / "SKILL.md")
        name = frontmatter.get("name")
        # Codex requires only non-empty and <=64 chars, but the agentskills.io spec
        # requires the directory and the name to agree (D4).
        assert name == skill_dir.name, f"{skill_dir}/SKILL.md declares name {name!r}"
        assert isinstance(name, str) and SKILL_NAME_PATTERN.match(name), (
            f"{skill_dir} name {name!r} is not lowercase-hyphenated"
        )
        assert len(name) <= 64, f"{skill_dir} name exceeds Codex's 64-character limit"


def test_agents_skill_has_a_nonempty_description() -> None:
    for skill_dir in _agents_skill_dirs():
        frontmatter = read_skill_frontmatter(skill_dir / "SKILL.md")
        description = frontmatter.get("description")
        # Codex selects skills on the description, so an empty one is unreachable.
        assert isinstance(description, str) and description.strip(), (
            f"{skill_dir}/SKILL.md has no usable description"
        )


def test_openai_yaml_mirrors_disable_model_invocation() -> None:
    """``openai.yaml`` appears exactly where the Claude twin disables model invocation.

    Claude's ``disable-model-invocation: true`` has no frontmatter equivalent in Codex;
    the nearest behavior is ``policy.allow_implicit_invocation: false`` in a sibling
    YAML (D7).
    """
    for skill_name, claude_file in _claude_twins():
        twin_disables = "disable-model-invocation: true" in claude_file.read_text()
        policy_file = _agents_skill(skill_name) / "agents" / "openai.yaml"
        assert policy_file.is_file() == twin_disables, (
            f"{claude_file} disable-model-invocation={twin_disables} but "
            f"{policy_file} exists={policy_file.is_file()}"
        )
        if twin_disables:
            policy = yaml.safe_load(policy_file.read_text())
            assert policy["policy"]["allow_implicit_invocation"] is False


def test_no_agents_skill_uses_claude_argument_substitution() -> None:
    """Codex performs no argument substitution, so these tokens never resolve (D3)."""
    for skill_md in sorted(p for root in _agents_roots() for p in root.rglob("SKILL.md")):
        text = skill_md.read_text()
        for token in ("$ARGUMENTS", "$1", "$2"):
            assert token not in text, (
                f"{skill_md} contains {token}, which Codex passes through literally"
            )


#: Skills whose commands can run for minutes. Under Codex a still-running command returns a
#: session the model polls, and every poll is a billed turn (#126).
_LONG_COMMAND_SKILLS = ("sq-review", "sq-run", "sq-pr")
_WAITING_HEADING = "## Waiting on the command"


def _waiting_section(skill_name: str) -> str:
    text = (_agents_skill(skill_name) / "SKILL.md").read_text()
    assert _WAITING_HEADING in text, f"{skill_name} has no '{_WAITING_HEADING}' section (#126)"
    section = text.split(_WAITING_HEADING, 1)[1]
    return section.split("\n---\n", 1)[0].strip()


def test_long_command_skills_carry_one_waiting_rule() -> None:
    """#126: the rule must be in every long-command skill, word for word, and must
    name Codex's long empty poll — the default 5 s poll is what burned a session."""
    reference = _waiting_section(_LONG_COMMAND_SKILLS[0])
    assert "write_stdin" in reference
    assert "300000" in reference
    for skill_name in _LONG_COMMAND_SKILLS[1:]:
        assert _waiting_section(skill_name) == reference, f"{skill_name} waiting rule drifted"


#: Skills whose commands reach a provider or GitHub and so hit Codex's sandbox (928 D12).
_SANDBOX_HINT_SKILLS = ("sq-review", "sq-run", "sq-pr")
_SANDBOX_HINT_HEADING = "## If Codex blocks the command"
_SANDBOX_README_SECTION = "Codex sandbox approval rule"


def test_network_skills_carry_the_sandbox_hint() -> None:
    for skill_name in _SANDBOX_HINT_SKILLS:
        text = (_agents_skill(skill_name) / "SKILL.md").read_text()
        assert _SANDBOX_HINT_HEADING in text, f"{skill_name} has no sandbox hint (#127)"
        assert _SANDBOX_README_SECTION in text, f"{skill_name} hint does not name the README section"


def test_readme_has_the_section_the_sandbox_hint_names() -> None:
    readme = Path(__file__).resolve().parents[2] / "README.md"
    assert f"### {_SANDBOX_README_SECTION}" in readme.read_text()


def test_drift_guard_fails_on_a_command_with_no_twin(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The guard has teeth — verified against a copy, never the real bundle."""
    bundle = tmp_path / "commands"
    shutil.copytree(get_commands_source(), bundle)
    (bundle / "sq" / "newcommand.md").write_text("a command with no agents twin")

    monkeypatch.setattr("squadron.cli.commands.install.get_commands_source", lambda: bundle)
    with pytest.raises(AssertionError, match="no agents twin"):
        test_every_claude_command_has_an_agents_twin()


# ---------------------------------------------------------------------------
# Slice 925: --ide and --local
# ---------------------------------------------------------------------------


def _install_with(runner_: CliRunner, target: Path, *flags: str) -> object:
    return runner_.invoke(
        app,
        [
            "install-commands",
            "--target",
            str(target),
            "--receipts-dir",
            str(_receipts_dir(target)),
            *flags,
        ],
    )


def _agents_skill_names() -> set[str]:
    return {d.name for d in _agents_skill_dirs()}


def test_agents_install_writes_every_skill_directory(tmp_path: Path) -> None:
    result = _install_with(runner, tmp_path, "--ide", "codex")
    assert result.exit_code == 0  # type: ignore[attr-defined]

    for skill_name in _agents_skill_names():
        assert (tmp_path / skill_name / "SKILL.md").is_file()

    # The nested policy file rides along with its skill directory.
    assert (tmp_path / "analysis-tech-debt-audit" / "agents" / "openai.yaml").is_file()

    receipt = _receipts_dir(tmp_path) / "squadron-commands-agents.toml"
    assert receipt.is_file()


def test_agents_install_lists_what_it_wrote(tmp_path: Path) -> None:
    result = _install_with(runner, tmp_path, "--ide", "codex")
    output = result.output  # type: ignore[attr-defined]
    assert "sq-review/SKILL.md" in output
    assert "analysis-tech-debt-audit/agents/openai.yaml" in output


@pytest.mark.parametrize("spelling", ["codex", "openai", "agents"])
def test_agents_aliases_produce_identical_results(spelling: str, tmp_path: Path) -> None:
    target = tmp_path / spelling
    result = _install_with(runner, target, "--ide", spelling)
    assert result.exit_code == 0  # type: ignore[attr-defined]

    written = {str(p.relative_to(target)) for p in target.rglob("*") if p.is_file()}
    expected = {
        str(p.relative_to(root)) for root in _agents_roots() for p in root.rglob("*") if p.is_file()
    }
    assert written == expected


@pytest.mark.parametrize("spelling", ["copilot", "cursor", "nonsense", ""])
def test_unknown_ide_exits_two_naming_the_accepted_values(spelling: str, tmp_path: Path) -> None:
    result = _install_with(runner, tmp_path, "--ide", spelling)
    assert result.exit_code == 2  # type: ignore[attr-defined]
    output = result.output  # type: ignore[attr-defined]
    for accepted in ("claude", "agents", "codex", "openai"):
        assert accepted in output


def test_local_writes_under_the_cwd_relative_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = tmp_path / "project"
    project.mkdir()
    monkeypatch.chdir(project)
    receipts = tmp_path / "receipts"

    result = runner.invoke(
        app,
        ["install-commands", "--local", "--receipts-dir", str(receipts)],
    )
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert (project / ".claude" / "commands" / "sq" / "review.md").is_file()
    assert (receipts / "squadron-commands-local.toml").is_file()
    # The machine receipt is untouched by a local install.
    assert not (receipts / "squadron-commands.toml").exists()


def test_target_beats_local_and_says_so(tmp_path: Path) -> None:
    result = _install_with(runner, tmp_path, "--local")
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert (tmp_path / "sq" / "review.md").is_file()
    assert not (tmp_path / ".claude").exists()
    assert "--local ignored" in result.output  # type: ignore[attr-defined]
    # Receipt follows the honored scope, not the ignored flag.
    assert (_receipts_dir(tmp_path) / "squadron-commands.toml").is_file()


def test_claude_and_agents_receipts_coexist(tmp_path: Path) -> None:
    """Two targets, one receipts directory: neither install erases the other."""
    claude_dir = tmp_path / "claude"
    agents_dir = tmp_path / "agents"
    receipts = tmp_path / "shared-receipts"

    for flags, dest in ((("--ide", "claude"), claude_dir), (("--ide", "codex"), agents_dir)):
        result = runner.invoke(
            app,
            [
                "install-commands",
                "--target",
                str(dest),
                "--receipts-dir",
                str(receipts),
                *flags,
            ],
        )
        assert result.exit_code == 0  # type: ignore[attr-defined]

    assert (receipts / "squadron-commands.toml").is_file()
    assert (receipts / "squadron-commands-agents.toml").is_file()

    result = runner.invoke(
        app,
        [
            "uninstall-commands",
            "--target",
            str(agents_dir),
            "--receipts-dir",
            str(receipts),
            "--ide",
            "codex",
        ],
    )
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert not (agents_dir / "sq-review").exists()
    assert (claude_dir / "sq" / "review.md").is_file()
    assert (receipts / "squadron-commands.toml").is_file()


def test_no_test_touches_the_real_receipts_directory() -> None:
    """The helpers must never resolve to ``~/.config/squadron/receipts``.

    Asserted mechanically rather than trusted: these tests install and uninstall for
    real, and a receipt written to the user's own directory would make their next real
    uninstall act on files a test invented.
    """
    from squadron.skills.receipts import default_receipts_dir

    assert _receipts_dir(Path("/tmp/pytest-example/target")) != default_receipts_dir()
    assert default_receipts_dir() not in _receipts_dir(Path("/tmp/pytest-example/target")).parents


# ---------------------------------------------------------------------------
# Slice 925 (D6): uninstall acts on the receipt's recorded destination
# ---------------------------------------------------------------------------


def test_local_uninstall_from_another_directory_still_removes_the_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The bug D6 fixes: a --local receipt records an absolute path.

    Resolving the destination from the flags instead would look under directory B's
    ``.claude/commands``, find nothing, and report a successful removal of zero files
    while everything stayed in place under A.
    """
    project_a = tmp_path / "a"
    project_b = tmp_path / "b"
    project_a.mkdir()
    project_b.mkdir()
    receipts = tmp_path / "receipts"

    monkeypatch.chdir(project_a)
    result = runner.invoke(app, ["install-commands", "--local", "--receipts-dir", str(receipts)])
    assert result.exit_code == 0  # type: ignore[attr-defined]
    installed = project_a / ".claude" / "commands" / "sq" / "review.md"
    assert installed.is_file()

    monkeypatch.chdir(project_b)
    result = runner.invoke(app, ["uninstall-commands", "--local", "--receipts-dir", str(receipts)])
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert not installed.exists()
    assert "Removed 0 command(s)" not in result.output  # type: ignore[attr-defined]


def test_target_disagreeing_with_the_receipt_exits_one_and_removes_nothing(
    tmp_path: Path,
) -> None:
    installed_at = tmp_path / "installed"
    elsewhere = tmp_path / "elsewhere"
    _install(runner, installed_at)
    assert (installed_at / "sq" / "review.md").is_file()

    result = runner.invoke(
        app,
        [
            "uninstall-commands",
            "--target",
            str(elsewhere),
            "--receipts-dir",
            str(_receipts_dir(installed_at)),
        ],
    )
    assert result.exit_code == 1  # type: ignore[attr-defined]

    # Rich wraps long paths across lines, also inside the final component.
    output = result.output.replace("\n", "")  # type: ignore[attr-defined]
    assert elsewhere.name in output
    assert installed_at.name in output

    # Nothing removed, and the receipt survives so a correct uninstall still works.
    assert (installed_at / "sq" / "review.md").is_file()
    assert _receipt_path(installed_at).is_file()


def test_agents_uninstall_prunes_nested_skill_directories(tmp_path: Path) -> None:
    """A skill's ``agents/`` subdirectory must not be left behind as an empty shell."""
    _install_with(runner, tmp_path, "--ide", "codex")
    assert (tmp_path / "analysis-tech-debt-audit" / "agents" / "openai.yaml").is_file()

    result = runner.invoke(
        app,
        [
            "uninstall-commands",
            "--ide",
            "codex",
            "--target",
            str(tmp_path),
            "--receipts-dir",
            str(_receipts_dir(tmp_path)),
        ],
    )
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert not (tmp_path / "analysis-understand").exists()
    assert not (tmp_path / "sq-review").exists()


def test_a_directory_holding_a_user_file_is_not_pruned(tmp_path: Path) -> None:
    _install_with(runner, tmp_path, "--ide", "codex")
    keeper = tmp_path / "sq-review" / "notes.md"
    keeper.write_text("my own notes")

    result = runner.invoke(
        app,
        [
            "uninstall-commands",
            "--ide",
            "codex",
            "--target",
            str(tmp_path),
            "--receipts-dir",
            str(_receipts_dir(tmp_path)),
        ],
    )
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert keeper.read_text() == "my own notes"
    assert not (tmp_path / "sq-review" / "SKILL.md").exists()


@pytest.mark.parametrize("target", list(CommandTarget))
def test_no_test_writes_under_a_real_machine_root(
    target: CommandTarget, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A default-destination install lands under ``HOME`` — so ``HOME`` must be fake.

    An install with no ``--target`` resolves under the real home directory: for agents
    that is ``~/.agents/skills``, a path this slice introduced and #47 is about. This
    asserts the resolution is genuinely home-relative (so a patched ``HOME`` redirects
    it) and that the real one is never what a test reaches.
    """
    real_home = Path.home()
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))

    resolved = DELIVERIES[target].resolve_root(local=False)
    assert resolved.is_relative_to(tmp_path), (
        f"{target} resolves to {resolved}, which a patched HOME does not redirect — "
        f"a test with no --target would write to the user's own machine"
    )
    assert not resolved.is_relative_to(real_home)


def test_reinstall_then_uninstall_spares_a_user_file_in_a_skill_dir(tmp_path: Path) -> None:
    """The full sequence the receipt-ownership bug needed: install, add, reinstall, uninstall.

    The earlier test adds the user's file after a single install and only checks
    pruning, so it never exercised the reinstall that captured the file into the
    receipt. This is #65's failure mode reaching the agents tree.
    """
    _install_with(runner, tmp_path, "--ide", "codex")
    keeper = tmp_path / "sq-review" / "notes.md"
    keeper.write_text("my own notes")

    reinstall = _install_with(runner, tmp_path, "--ide", "codex")
    assert reinstall.exit_code == 0  # type: ignore[attr-defined]
    assert "notes.md" not in reinstall.output  # type: ignore[attr-defined]

    import tomllib

    receipt = tomllib.loads((_receipts_dir(tmp_path) / "squadron-commands-agents.toml").read_text())
    assert not any("notes.md" in entry for entry in receipt["files_written"])

    result = runner.invoke(
        app,
        [
            "uninstall-commands",
            "--ide",
            "codex",
            "--target",
            str(tmp_path),
            "--receipts-dir",
            str(_receipts_dir(tmp_path)),
        ],
    )
    assert result.exit_code == 0  # type: ignore[attr-defined]
    assert keeper.read_text() == "my own notes"


def test_uninstall_finds_the_receipt_an_overridden_local_install_wrote(tmp_path: Path) -> None:
    """Install and uninstall must agree on which scope the receipt was named for.

    Install names the receipt for the scope it *honored*, so `--target X --local`
    writes the machine-scope receipt. Uninstall naming it from the flags as given
    looked up a receipt nobody wrote, said "nothing to remove", and told the user to
    re-install — with the real receipt sitting beside it.
    """
    target = tmp_path / "target"
    result = _install_with(runner, target, "--local")
    assert result.exit_code == 0  # type: ignore[attr-defined]
    assert (_receipts_dir(target) / "squadron-commands.toml").is_file()

    result = runner.invoke(
        app,
        [
            "uninstall-commands",
            "--target",
            str(target),
            "--receipts-dir",
            str(_receipts_dir(target)),
            "--local",
        ],
    )
    assert result.exit_code == 0  # type: ignore[attr-defined]

    output = result.output  # type: ignore[attr-defined]
    assert "Nothing to remove" not in output
    assert "--local ignored" in output
    assert not (target / "sq" / "review.md").exists()


@pytest.mark.parametrize("respell", [lambda p: f"{p}/", lambda p: f"{p}/./", lambda p: f"{p}/x/.."])
def test_uninstall_accepts_an_equivalent_spelling_of_the_target(
    respell: object, tmp_path: Path
) -> None:
    """The D6 guard compares directories, not strings.

    A lexical comparison refused every spelling but the one originally typed —
    trailing slash, `..` segments, symlinks — with "nothing was removed", even
    though the path named the same directory.
    """
    target = tmp_path / "target"
    _install(runner, target)
    assert callable(respell)

    result = runner.invoke(
        app,
        [
            "uninstall-commands",
            "--target",
            respell(target),
            "--receipts-dir",
            str(_receipts_dir(target)),
        ],
    )
    assert result.exit_code == 0, result.output  # type: ignore[attr-defined]
    assert not (target / "sq" / "review.md").exists()


def test_uninstall_still_refuses_a_genuinely_different_target(tmp_path: Path) -> None:
    """Canonicalizing must not weaken the guard it makes usable."""
    installed_at = tmp_path / "installed"
    _install(runner, installed_at)

    result = runner.invoke(
        app,
        [
            "uninstall-commands",
            "--target",
            str(tmp_path / "somewhere-else"),
            "--receipts-dir",
            str(_receipts_dir(installed_at)),
        ],
    )
    assert result.exit_code == 1  # type: ignore[attr-defined]
    assert (installed_at / "sq" / "review.md").is_file()


def test_a_relative_target_is_recorded_as_an_absolute_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The receipt's destination must mean the same thing from any directory."""
    monkeypatch.chdir(tmp_path)
    receipts = tmp_path / "receipts"
    result = runner.invoke(
        app,
        ["install-commands", "--target", "relative-dir", "--receipts-dir", str(receipts)],
    )
    assert result.exit_code == 0  # type: ignore[attr-defined]

    import tomllib

    receipt = tomllib.loads((receipts / "squadron-commands.toml").read_text())
    assert Path(receipt["destination"]).is_absolute()


def test_install_to_a_new_destination_spares_a_user_file_of_the_same_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Stale-removal applies only where the previous install actually wrote.

    A receipt records its destination, and ``--target`` can move it between runs under
    the same pack name. Resolving the old receipt's entries against the *new*
    destination deleted a same-named file belonging to the user and reported removals
    that never happened — #65's ownership confusion via a destination switch.
    """
    bundle = tmp_path / "bundle"
    (bundle / "sq").mkdir(parents=True)
    (bundle / "sq" / "review.md").write_text("squadron")
    (bundle / "sq" / "retired.md").write_text("squadron")
    monkeypatch.setattr(install_module, "get_commands_source", lambda: bundle)

    first = tmp_path / "first"
    receipts = tmp_path / "receipts"
    result = runner.invoke(
        app,
        ["install-commands", "--target", str(first), "--receipts-dir", str(receipts)],
    )
    assert result.exit_code == 0  # type: ignore[attr-defined]

    # The bundle drops a file, and the user happens to own one by that name elsewhere.
    (bundle / "sq" / "retired.md").unlink()
    second = tmp_path / "second"
    (second / "sq").mkdir(parents=True)
    keeper = second / "sq" / "retired.md"
    keeper.write_text("my own file")

    result = runner.invoke(
        app,
        ["install-commands", "--target", str(second), "--receipts-dir", str(receipts)],
    )
    assert result.exit_code == 0  # type: ignore[attr-defined]

    assert keeper.read_text() == "my own file"
    # No phantom removal reported, and the first destination is untouched.
    assert "Removed" not in result.output  # type: ignore[attr-defined]
    assert (first / "sq" / "retired.md").is_file()


def test_install_to_a_new_destination_says_the_old_one_is_orphaned(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Leaving files behind silently is the failure this warning exists to prevent."""
    bundle = tmp_path / "bundle"
    (bundle / "sq").mkdir(parents=True)
    (bundle / "sq" / "review.md").write_text("squadron")
    monkeypatch.setattr(install_module, "get_commands_source", lambda: bundle)

    receipts = tmp_path / "receipts"
    first = tmp_path / "first"
    runner.invoke(
        app,
        ["install-commands", "--target", str(first), "--receipts-dir", str(receipts)],
    )
    result = runner.invoke(
        app,
        [
            "install-commands",
            "--target",
            str(tmp_path / "second"),
            "--receipts-dir",
            str(receipts),
        ],
    )

    assert result.exit_code == 0  # type: ignore[attr-defined]
    assert "first" in result.output  # type: ignore[attr-defined]
    assert "uninstall them there first" in result.output  # type: ignore[attr-defined]


def test_reinstalling_to_the_same_destination_still_removes_stale_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The destination guard must not disable stale-removal in the ordinary case."""
    bundle = tmp_path / "bundle"
    (bundle / "sq").mkdir(parents=True)
    (bundle / "sq" / "review.md").write_text("squadron")
    (bundle / "sq" / "retired.md").write_text("squadron")
    monkeypatch.setattr(install_module, "get_commands_source", lambda: bundle)

    target = tmp_path / "target"
    receipts = tmp_path / "receipts"
    argv = ["install-commands", "--target", str(target), "--receipts-dir", str(receipts)]
    runner.invoke(app, argv)
    assert (target / "sq" / "retired.md").is_file()

    (bundle / "sq" / "retired.md").unlink()
    result = runner.invoke(app, argv)

    assert result.exit_code == 0  # type: ignore[attr-defined]
    assert not (target / "sq" / "retired.md").exists()
    assert "Removed 1 stale command(s)" in result.output  # type: ignore[attr-defined]


# ---------------------------------------------------------------------------
# Monitor skill: no session summary when the run stopped short
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("relative", ["sq/monitor.md", "agents/sq-monitor/SKILL.md"])
def test_monitor_skips_summary_for_paused_or_failed_runs(relative: str) -> None:
    """A paused or failed run is not finished; summarizing it spends tokens for nothing."""
    content = (get_commands_source() / relative).read_text()
    step3 = content.split("## Step 3", 1)[1].split("## Step 4", 1)[0]
    assert "Step 6" not in step3, f"{relative}: Step 3 routes a stopped run to the summary step"


@pytest.mark.parametrize("relative", ["sq/monitor.md", "agents/sq-monitor/SKILL.md"])
def test_monitor_waits_in_chunks_under_the_prompt_cache_ttl(relative: str) -> None:
    """One blocking wait outlives the 1-hour prompt cache; chunked waits keep it warm (#412)."""
    content = (get_commands_source() / relative).read_text()
    step2 = content.split("## Step 2", 1)[1].split("## Step 3", 1)[0]
    assert "sq runs wait <run-id> --json --timeout 3000" in step2, relative
    assert "Exit 4" in step2, f"{relative}: Step 2 does not say what a timed-out wait means"
    assert "re-run the wait" not in step2, f"{relative}: Step 2 still forbids waiting again"


@pytest.mark.parametrize("relative", ["sq/monitor.md", "agents/sq-monitor/SKILL.md"])
def test_monitor_accepts_a_not_converging_pause_unless_a_split_is_advised(relative: str) -> None:
    """The generic review branch runs one more paid round, so this branch must come first."""
    content = (get_commands_source() / relative).read_text()
    step3 = content.split("## Step 3", 1)[1].split("## Step 4", 1)[0]
    before, _, rest = step3.partition(f"`kind` is `{CheckpointKind.NOT_CONVERGING}`")
    assert rest, f"{relative}: Step 3 has no not_converging branch"
    assert "`review_file` is set" not in before, f"{relative}: the branch comes too late"

    branch = rest.split("\n", 1)[0]
    assert "Never resume this pause without `--decision accept`" in branch, relative
    held, _, accepted = branch.partition("Otherwise")
    assert "split_advised" in held and "Step 7" in held, relative
    assert "sq run --resume" not in held, f"{relative}: a split-advised pause is resumed"
    assert "`sq run --resume <run-id> --decision accept`" in accepted, relative
    assert "`sq run --resume <run-id>`" not in branch, f"{relative}: the branch offers a paid round"


@pytest.mark.parametrize("relative", ["sq/monitor.md", "agents/sq-monitor/SKILL.md"])
def test_monitor_leaves_a_pause_to_the_pause_command(relative: str) -> None:
    """Both would answer it (#451). The run is still watched; other pauses are the monitor's."""
    content = (get_commands_source() / relative).read_text()
    step3 = content.split("## Step 3", 1)[1].split("## Step 4", 1)[0]
    paused = step3.split("- **3, paused:**", 1)[1].split("- **1, failed:**", 1)[0]
    intro, handled, *own = paused.split("\n  - ")
    assert "first item that fits" in intro, relative
    assert handled.startswith("`has_pause_command` is true, whatever the `kind`"), relative
    assert "Do not answer it and do not resume" in handled and "--after" in handled, relative
    assert "Step 7" not in handled, f"{relative}: the monitor stops watching"
    # A wait also times out while the resumed run works on.
    assert "`status` is `running`: the pause was cleared" in handled, relative
    assert not any("has_pause_command" in item for item in own), relative
    (question,) = [i for i in own if i.startswith(f"`kind` is `{CheckpointKind.AGENT_QUESTION}`")]
    assert '`sq run --resume <run-id> --instructions "<answer>"`' in question, relative


@pytest.mark.parametrize("relative", ["sq/monitor.md", "agents/sq-monitor/SKILL.md"])
def test_monitor_records_finding_outcomes(relative: str) -> None:
    """Slice 955 D5: the findings no reviser answered get their outcome from the monitor."""
    content = (get_commands_source() / relative).read_text()
    step4 = content.split("## Step 4", 1)[1].split("## Step 5", 1)[0]
    step5 = content.split("## Step 5", 1)[1].split("## Step 6", 1)[0]
    assert "sq review outcome show" in step4, relative
    assert "sq review outcome set" in step5, relative
    assert "reviser" in step5, f"{relative}: Step 5 does not say a reviser's answer is kept"
