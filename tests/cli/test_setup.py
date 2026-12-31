"""Tests for `sq setup` Typer command."""

from __future__ import annotations

import re
from pathlib import Path
from unittest.mock import call, patch

from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.doctor_checks import (
    SECTION_CONFIG,
    SECTION_INSTALL,
    SECTION_INTEGRATIONS,
    SECTION_PROVIDERS,
    CheckResult,
    CheckStatus,
    run_all_checks,
)
from squadron.cli.commands.setup_install import InstallOutcome
from squadron.cli.commands.setup_steps import DOCS_ANCHOR

runner = CliRunner()


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _ok(name: str, section: str) -> CheckResult:
    return CheckResult(name=name, status=CheckStatus.OK, detail=f"{name} ok", section=section)


def _warn(name: str, section: str, fix_hint: str | None = None) -> CheckResult:
    return CheckResult(
        name=name, status=CheckStatus.WARN, detail=f"{name} warn", fix_hint=fix_hint, section=section
    )


def _missing(
    name: str, section: str, fix_hint: str | None = "fix it", required: bool = True
) -> CheckResult:
    return CheckResult(
        name=name,
        status=CheckStatus.MISSING,
        detail=f"{name} missing",
        fix_hint=fix_hint,
        section=section,
        required=required,
    )


_MIXED_RESULTS = [
    _ok("squadron", SECTION_INSTALL),
    _warn("slash commands", SECTION_INSTALL, fix_hint="sq install-commands"),
    _missing("context-forge", SECTION_INTEGRATIONS, fix_hint="npm i -g cf"),
    _ok("openai", SECTION_PROVIDERS),
    _ok("at least one provider OK", SECTION_PROVIDERS),
    _missing("providers.toml", SECTION_CONFIG),
]

_ALL_OK_RESULTS = [
    _ok("squadron", SECTION_INSTALL),
    _ok("slash commands", SECTION_INSTALL),
    _ok("context-forge", SECTION_INTEGRATIONS),
    _ok("openai", SECTION_PROVIDERS),
    _ok("at least one provider OK", SECTION_PROVIDERS),
    _ok("providers.toml", SECTION_CONFIG),
]

_ALL_MISSING_RESULTS = [
    _ok("squadron", SECTION_INSTALL),
    _missing("slash commands", SECTION_INSTALL, fix_hint="sq install-commands", required=False),
    _missing("context-forge", SECTION_INTEGRATIONS, fix_hint="npm i -g @context-forge/cli"),
    _missing("at least one provider OK", SECTION_PROVIDERS, fix_hint="configure a profile"),
    _missing("providers.toml", SECTION_CONFIG),
]


# ---------------------------------------------------------------------------
# #57 (D5) -- INSTALL gets its own neutral icon, distinct from every other kind
# ---------------------------------------------------------------------------


def test_install_icon_differs_from_configure_in_glyph_and_color() -> None:
    from squadron.cli.commands.setup import _ICON
    from squadron.cli.commands.setup_steps import StepKind

    install_icon, install_color = _ICON[StepKind.INSTALL]
    configure_icon, configure_color = _ICON[StepKind.CONFIGURE]

    assert install_icon != configure_icon
    assert install_color != configure_color
    assert install_color != "red"


def test_install_icon_differs_from_already_done_and_optional() -> None:
    from squadron.cli.commands.setup import _ICON
    from squadron.cli.commands.setup_steps import StepKind

    install = _ICON[StepKind.INSTALL]
    assert install != _ICON[StepKind.ALREADY_DONE]
    assert install != _ICON[StepKind.OPTIONAL]


# ---------------------------------------------------------------------------
# T18a -- check-only mode with mixed fixture (MISSING present -> exit 1)
# ---------------------------------------------------------------------------


def test_check_only_mixed_exits_1() -> None:
    with patch("squadron.cli.commands.setup.run_all_checks", return_value=_MIXED_RESULTS):
        result = runner.invoke(app, ["setup", "--check-only"])
    assert result.exit_code == 1
    non_empty_lines = [line for line in result.output.splitlines() if line.strip()]
    assert len(non_empty_lines) == len(_MIXED_RESULTS)
    assert "$ " not in result.output


# ---------------------------------------------------------------------------
# T18b -- check-only mode with all-OK fixture -> exit 0 (SC4)
# ---------------------------------------------------------------------------


def test_check_only_all_ok_exits_0() -> None:
    with patch("squadron.cli.commands.setup.run_all_checks", return_value=_ALL_OK_RESULTS):
        result = runner.invoke(app, ["setup", "--check-only"])
    assert result.exit_code == 0
    non_empty_lines = [line for line in result.output.splitlines() if line.strip()]
    assert len(non_empty_lines) == len(_ALL_OK_RESULTS)
    assert "$ " not in result.output


# ---------------------------------------------------------------------------
# T19 -- non-interactive mode
# ---------------------------------------------------------------------------


def test_non_interactive_shows_commands() -> None:
    with patch("squadron.cli.commands.setup.run_all_checks", return_value=_ALL_MISSING_RESULTS):
        result = runner.invoke(app, ["setup", "--non-interactive"])
    assert result.exit_code == 1
    assert "$ npm i -g @context-forge/cli" in result.output


def test_non_interactive_all_ok_exits_0() -> None:
    with patch("squadron.cli.commands.setup.run_all_checks", return_value=_ALL_OK_RESULTS):
        result = runner.invoke(app, ["setup", "--non-interactive"])
    assert result.exit_code == 0


# ---------------------------------------------------------------------------
# T20 -- --profile filter
# ---------------------------------------------------------------------------


_PROVIDER_RESULTS_WITH_PROFILES = [
    _ok("squadron", SECTION_INSTALL),
    CheckResult(
        name="openai",
        status=CheckStatus.WARN,
        detail="no cred",
        fix_hint="set OPENAI_API_KEY",
        section=SECTION_PROVIDERS,
        required=False,
    ),
    CheckResult(
        name="openrouter",
        status=CheckStatus.WARN,
        detail="no cred",
        fix_hint="set OPENROUTER_API_KEY",
        section=SECTION_PROVIDERS,
        required=False,
    ),
    CheckResult(
        name="gemini",
        status=CheckStatus.WARN,
        detail="no cred",
        fix_hint="set GEMINI_API_KEY",
        section=SECTION_PROVIDERS,
        required=False,
    ),
    _missing("at least one provider OK", SECTION_PROVIDERS, fix_hint="configure a profile"),
]


def test_profile_filter_shows_only_matching_provider() -> None:
    from squadron.providers.base import ProfileName, ProviderType
    from squadron.providers.profiles import ProviderProfile

    _profiles = {
        "openai": ProviderProfile(
            name=ProfileName.OPENAI, provider=ProviderType.OPENAI, api_key_env="OPENAI_API_KEY"
        ),
        "openrouter": ProviderProfile(
            name=ProfileName.OPENROUTER,
            provider=ProviderType.OPENAI,
            api_key_env="OPENROUTER_API_KEY",
        ),
        "gemini": ProviderProfile(
            name=ProfileName.GEMINI, provider=ProviderType.OPENAI, api_key_env="GEMINI_API_KEY"
        ),
    }
    with (
        patch(
            "squadron.cli.commands.setup.run_all_checks",
            return_value=_PROVIDER_RESULTS_WITH_PROFILES,
        ),
        patch("squadron.cli.commands.setup_steps.get_all_profiles", return_value=_profiles),
    ):
        result = runner.invoke(app, ["setup", "--profile", "openai", "--check-only"])

    assert "openai" in result.output
    assert "openrouter" not in result.output
    assert "gemini" not in result.output


def test_profile_unknown_exits_64() -> None:
    from squadron.providers.base import ProfileName, ProviderType
    from squadron.providers.profiles import ProviderProfile

    _profiles = {
        "openai": ProviderProfile(
            name=ProfileName.OPENAI, provider=ProviderType.OPENAI, api_key_env="OPENAI_API_KEY"
        ),
    }
    with (
        patch("squadron.cli.commands.setup.run_all_checks", return_value=_ALL_OK_RESULTS),
        patch("squadron.cli.commands.setup_steps.get_all_profiles", return_value=_profiles),
    ):
        result = runner.invoke(app, ["setup", "--profile", "nonexistent", "--check-only"])
    assert result.exit_code == 64


# ---------------------------------------------------------------------------
# T21 -- --verbose reveals OPTIONAL steps
# ---------------------------------------------------------------------------


_WARN_ONLY_RESULTS = [
    _ok("squadron", SECTION_INSTALL),
    _warn("project .env", SECTION_CONFIG),
]


def test_verbose_reveals_optional_in_non_interactive() -> None:
    with patch("squadron.cli.commands.setup.run_all_checks", return_value=_WARN_ONLY_RESULTS):
        result_default = runner.invoke(app, ["setup", "--non-interactive"])
        result_verbose = runner.invoke(app, ["setup", "--non-interactive", "--verbose"])

    default_lines = result_default.output.count("\n")
    verbose_lines = result_verbose.output.count("\n")
    assert verbose_lines > default_lines


# ---------------------------------------------------------------------------
# T22 -- interactive q-quit exits 2
# ---------------------------------------------------------------------------


def test_interactive_q_exits_2() -> None:
    with patch("squadron.cli.commands.setup.run_all_checks", return_value=_ALL_MISSING_RESULTS):
        result = runner.invoke(app, ["setup"], input="q\n")
    assert result.exit_code == 2


# ---------------------------------------------------------------------------
# T22b -- informational optional step (no recheck) renders without trapping
# ---------------------------------------------------------------------------


def test_interactive_informational_step_does_not_block() -> None:
    """An OPTIONAL step with no recheck (e.g. Claude Code CLI) is rendered and
    skipped without prompting — feeding no input still reaches exit 0."""
    results = [
        _ok("squadron", SECTION_INSTALL),
        _warn(
            "Claude Code CLI",
            SECTION_INTEGRATIONS,
            fix_hint="npm i -g @anthropic-ai/claude-code",
        ),
    ]
    with patch("squadron.cli.commands.setup.run_all_checks", return_value=results):
        # --verbose so the OPTIONAL step is revealed; empty input must not hang.
        result = runner.invoke(app, ["setup", "--verbose"], input="")
    assert result.exit_code == 0
    assert "Claude Code CLI" in result.output
    # The interactive prompt must NOT appear for this informational step.
    assert "[Enter] when done" not in result.output


# ---------------------------------------------------------------------------
# T23 -- interactive recheck loop (MISSING -> OK on second call)
# ---------------------------------------------------------------------------


def test_interactive_recheck_resolves_step() -> None:
    """First recheck returns MISSING; second returns OK -> step resolves, exit 0."""
    call_count = 0

    def mock_check_context_forge() -> CheckResult:
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return CheckResult(
                name="context-forge",
                status=CheckStatus.MISSING,
                detail="not found",
                section=SECTION_INTEGRATIONS,
            )
        return CheckResult(
            name="context-forge",
            status=CheckStatus.OK,
            detail="cf at /usr/local/bin/cf",
            section=SECTION_INTEGRATIONS,
        )

    single_missing = [
        CheckResult(
            name="context-forge",
            status=CheckStatus.MISSING,
            detail="not found",
            fix_hint="npm i -g cf",
            section=SECTION_INTEGRATIONS,
        )
    ]

    # Final run_all_checks call returns all OK
    all_ok_final = [_ok("context-forge", SECTION_INTEGRATIONS)]

    with (
        patch(
            "squadron.cli.commands.setup.run_all_checks",
            side_effect=[single_missing, all_ok_final],
        ),
        patch(
            "squadron.cli.commands.setup_steps._RECHECK_MAP",
            {"context-forge": mock_check_context_forge},
        ),
        # Unpatched, each Enter runs a real `npm install -g`, which takes `cf` away for a
        # moment from every test running beside this one.
        patch(
            "squadron.cli.commands.setup.run_install",
            return_value=InstallOutcome(succeeded=True, message="installed"),
        ) as run_install,
    ):
        # Enter once -> MISSING recheck, enter again -> OK recheck
        result = runner.invoke(app, ["setup"], input="\n\n")

    assert result.exit_code == 0
    assert run_install.call_args_list == [call("context-forge")] * 2


# ---------------------------------------------------------------------------
# T24 -- internal-error path exits 3
# ---------------------------------------------------------------------------


def test_internal_error_exits_3() -> None:
    with patch("squadron.cli.commands.setup.run_all_checks", side_effect=RuntimeError("boom")):
        result = runner.invoke(app, ["setup", "--check-only"])
    assert result.exit_code == 3
    combined = result.output + (result.stderr or "")
    assert "sq doctor" in combined


# ---------------------------------------------------------------------------
# Issue #29: remediation links must resolve
# ---------------------------------------------------------------------------


def _quickstart_anchors() -> set[str]:
    """GitHub-style anchor slugs for every heading in QUICKSTART.md."""
    quickstart = Path(__file__).resolve().parents[2] / "docs" / "QUICKSTART.md"
    anchors: set[str] = set()
    for line in quickstart.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^#+\s+(.*)$", line)
        if match is None:
            continue
        title = re.sub(r"[`*_]", "", match.group(1).strip().lower())
        title = re.sub(r"[^\w\s-]", "", title)
        anchors.add(re.sub(r"\s+", "-", title).strip("-"))
    return anchors


def test_every_docs_anchor_resolves() -> None:
    """A remediation link that goes nowhere strands the user it was meant to help.

    All seven anchors were dead before #29: they pointed at 'step-N-...'
    headings that never existed in QUICKSTART.md.
    """
    anchors = _quickstart_anchors()
    assert anchors, "no headings parsed from QUICKSTART.md"

    dead = {name: ref for name, ref in DOCS_ANCHOR.items() if ref.split("#", 1)[1] not in anchors}
    assert not dead, f"dead QUICKSTART anchors: {dead}"


def test_docs_anchors_all_target_quickstart() -> None:
    """Guard the parsing assumption above: every value is a QUICKSTART link."""
    for name, ref in DOCS_ANCHOR.items():
        assert ref.startswith("docs/QUICKSTART.md#"), f"{name} -> {ref}"


# ---------------------------------------------------------------------------
# Slice 925: --ide selects which command target setup offers
# ---------------------------------------------------------------------------


def test_setup_ide_codex_offers_only_the_agents_step() -> None:
    with patch("shutil.which", return_value="/usr/bin/anything"):
        result = runner.invoke(app, ["setup", "--check-only", "--ide", "codex"])

    assert result.exit_code in (0, 1)
    assert "Install Codex skills" in result.output
    assert "Install slash commands" not in result.output


def test_setup_default_offers_only_the_claude_step() -> None:
    with patch("shutil.which", return_value="/usr/bin/anything"):
        result = runner.invoke(app, ["setup", "--check-only"])

    assert result.exit_code in (0, 1)
    assert "slash commands" in result.output
    assert "Codex skills" not in result.output


def test_setup_rejects_an_unknown_ide() -> None:
    result = runner.invoke(app, ["setup", "--check-only", "--ide", "copilot"])

    assert result.exit_code == 2
    for accepted in ("claude", "agents", "codex", "openai"):
        assert accepted in result.output


def test_both_command_check_names_are_registered_in_every_name_keyed_table() -> None:
    """The two command check names must resolve in all five tables (D9).

    Scoped to these two names deliberately: ``DOCS_ANCHOR`` also carries an
    ``anthropic`` key for a user-defined profile that ``BUILT_IN_PROFILES`` does not
    contain, so a blanket "every key appears in some check output" assertion fails on a
    clean machine for reasons unrelated to this slice. Removing that key is out of
    scope.
    """
    from squadron.cli.commands.setup_install import installer_for
    from squadron.cli.commands.setup_steps import (
        _EXPLANATION,
        _RECHECK_MAP,
        DOCS_ANCHOR,
        _human_title,
    )
    from squadron.skills.targets import DELIVERIES, CommandTarget

    for command_target in CommandTarget:
        check_name = DELIVERIES[command_target].check_name

        with patch("shutil.which", return_value="/usr/bin/anything"):
            emitted = {r.name for r in run_all_checks(ide=command_target)}
        assert check_name in emitted, f"{check_name!r} never appears in a checks run"

        assert check_name in _RECHECK_MAP, f"{check_name!r} missing from _RECHECK_MAP"
        assert check_name in DOCS_ANCHOR, f"{check_name!r} missing from DOCS_ANCHOR"
        assert check_name in _EXPLANATION, f"{check_name!r} missing from _EXPLANATION"
        assert installer_for(check_name) is not None, f"{check_name!r} has no installer"

        # _TITLE_MAP is a function local, so it is probed through its accessor.
        titled = _human_title(
            CheckResult(
                name=check_name,
                status=CheckStatus.WARN,
                detail="",
                section=SECTION_INSTALL,
                required=False,
            )
        )
        assert titled != check_name, f"{check_name!r} has no entry in _TITLE_MAP"


def test_non_interactive_shows_codex_sign_in_step() -> None:
    """Slice 129: with no Codex login, setup shows the optional sign-in step."""
    result = runner.invoke(app, ["setup", "--non-interactive"])
    assert "Sign in to Codex" in result.output
