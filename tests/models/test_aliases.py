"""Tests for the model alias registry."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from squadron.core.models import Effort
from squadron.models.aliases import (
    UnknownModelAliasError,
    effort_refusal,
    get_all_aliases,
    load_builtin_aliases,
    load_user_aliases,
    model_effort,
    model_effort_levels,
    model_max_output_tokens,
    require_known_model,
    resolve_model_alias,
)

# ---------------------------------------------------------------------------
# resolve_model_alias — built-in aliases
# ---------------------------------------------------------------------------


def test_resolve_opus() -> None:
    """opus resolves to claude-opus-5-6 on sdk profile."""
    model, profile = resolve_model_alias("opus")
    assert model == "claude-opus-5-6"
    assert profile == "sdk"


def test_resolve_gpt54_mini() -> None:
    """gpt54-mini resolves to gpt-5.4-mini on openai profile."""
    model, profile = resolve_model_alias("gpt54-mini")
    assert model == "gpt-5.4-mini"
    assert profile == "openai"


def test_resolve_unknown_passthrough() -> None:
    """Unknown model name passes through unchanged with None profile."""
    model, profile = resolve_model_alias("unknown-model")
    assert model == "unknown-model"
    assert profile is None


def test_resolve_sonnet() -> None:
    """sonnet resolves to claude-sonnet-5-6 on sdk profile."""
    model, profile = resolve_model_alias("sonnet")
    assert model == "claude-sonnet-5-6"
    assert profile == "sdk"


@pytest.mark.parametrize("family", ["opus", "sonnet"])
def test_effort_variant_is_the_same_model_as_its_family(family: str) -> None:
    """Moving one and not the other would compare two models as if only effort differed."""
    for name in (family, f"{family}5"):
        assert resolve_model_alias(f"{name}-high") == resolve_model_alias(name)
    assert resolve_model_alias(f"{family}5")[0] == f"claude-{family}-5-5"


def test_resolve_codex() -> None:
    """codex resolves to gpt-5.3-codex on openai profile (unchanged)."""
    model, profile = resolve_model_alias("codex")
    assert model == "gpt-5.3-codex"
    assert profile == "openai"


def test_resolve_sol() -> None:
    """sol resolves to gpt-6.2-sol on openai-oauth profile."""
    model, profile = resolve_model_alias("sol")
    assert model == "gpt-6.2-sol"
    assert profile == "openai-oauth"


def test_resolve_luna() -> None:
    """luna resolves to gpt-6-luna on openai-oauth profile."""
    model, profile = resolve_model_alias("luna")
    assert model == "gpt-6-luna"
    assert profile == "openai-oauth"


def test_resolve_terra() -> None:
    """terra resolves to gpt-6.1-terra on openai-oauth profile."""
    assert resolve_model_alias("terra") == ("gpt-6.1-terra", "openai-oauth")


@pytest.mark.parametrize(
    ("alias", "model_id"),
    [
        ("hy4", "tencent/hy4"),
        ("hy4-flash", "tencent/hy4-flash"),
        ("minimax31-flash", "minimax/minimax-m3.1-flash"),
    ],
)
def test_resolve_cheap_openrouter_builtins(alias: str, model_id: str) -> None:
    """The Tencent and MiniMax flash aliases ship in the packaged set."""
    assert alias in load_builtin_aliases()
    assert resolve_model_alias(alias) == (model_id, "openrouter")


def test_sol_r_ships_as_openrouter_fallback_for_sol() -> None:
    """sol-r reaches the same model as sol through OpenRouter, priced the same."""
    builtins = load_builtin_aliases()
    assert resolve_model_alias("sol-r") == ("openai/gpt-6.2-sol", "openrouter")
    assert builtins["sol-r"].get("pricing") == builtins["sol"].get("pricing")


# ---------------------------------------------------------------------------
# User alias overrides
# ---------------------------------------------------------------------------


def test_user_alias_overrides_builtin(tmp_path: Path) -> None:
    """User alias overrides a built-in alias by name."""
    toml_content = """
[aliases]
opus = { profile = "openrouter", model = "anthropic/claude-opus-custom" }
"""
    toml_file = tmp_path / "models.toml"
    toml_file.write_text(toml_content)

    with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
        model, profile = resolve_model_alias("opus")
        assert model == "anthropic/claude-opus-custom"
        assert profile == "openrouter"


def test_user_alias_adds_new_entry(tmp_path: Path) -> None:
    """User alias adds a new entry not in built-ins."""
    toml_content = """
[aliases]
kimi-custom = { profile = "openrouter", model = "moonshotai/kimi-k2.7-code" }
"""
    toml_file = tmp_path / "models.toml"
    toml_file.write_text(toml_content)

    with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
        model, profile = resolve_model_alias("kimi-custom")
        assert model == "moonshotai/kimi-k2.7-code"
        assert profile == "openrouter"


# ---------------------------------------------------------------------------
# load_user_aliases — edge cases
# ---------------------------------------------------------------------------


def test_missing_models_toml_returns_empty() -> None:
    """Missing models.toml returns empty dict without error."""
    with patch(
        "squadron.models.aliases.models_toml_path",
        return_value=Path("/nonexistent/models.toml"),
    ):
        aliases = load_user_aliases()
        assert aliases == {}


def test_malformed_toml_raises_error(tmp_path: Path) -> None:
    """Malformed TOML file raises ValueError with helpful message."""
    toml_file = tmp_path / "models.toml"
    toml_file.write_text("this is not valid toml [[[")

    with (
        patch("squadron.models.aliases.models_toml_path", return_value=toml_file),
        pytest.raises(ValueError, match="Invalid TOML"),
    ):
        load_user_aliases()


def test_toml_without_aliases_section(tmp_path: Path) -> None:
    """TOML file without [aliases] section returns empty dict."""
    toml_file = tmp_path / "models.toml"
    toml_file.write_text("[settings]\nfoo = 'bar'\n")

    with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
        aliases = load_user_aliases()
        assert aliases == {}


# ---------------------------------------------------------------------------
# get_all_aliases — merged view
# ---------------------------------------------------------------------------


def test_get_all_aliases_includes_builtins(tmp_path: Path) -> None:
    """get_all_aliases returns all built-in aliases when no user file."""
    with patch(
        "squadron.models.aliases.models_toml_path",
        return_value=tmp_path / "models.toml",
    ):
        aliases = get_all_aliases()
        assert "opus" in aliases
        assert "sonnet" in aliases
        assert "gpt54-mini" in aliases
        assert len(aliases) >= len(load_builtin_aliases())


def test_get_all_aliases_merges_user(tmp_path: Path) -> None:
    """get_all_aliases merges user aliases with built-ins."""
    toml_content = """
[aliases]
kimi-custom = { profile = "openrouter", model = "moonshotai/kimi-k2.7-code" }
"""
    toml_file = tmp_path / "models.toml"
    toml_file.write_text(toml_content)

    with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
        aliases = get_all_aliases()
        assert "kimi-custom" in aliases
        assert "opus" in aliases  # built-in still present
        assert aliases["kimi-custom"]["model"] == "moonshotai/kimi-k2.7-code"


# ---------------------------------------------------------------------------
# load_builtin_aliases — data/ TOML source
# ---------------------------------------------------------------------------


def testload_builtin_aliases_nonempty() -> None:
    """load_builtin_aliases returns a non-empty dict."""
    aliases = load_builtin_aliases()
    assert len(aliases) > 0


def testload_builtin_aliases_contains_claude() -> None:
    """load_builtin_aliases contains opus, sonnet, haiku."""
    aliases = load_builtin_aliases()
    assert "opus" in aliases
    assert "sonnet" in aliases
    assert "haiku" in aliases


# ---------------------------------------------------------------------------
# max_output_tokens (slice 924 D4)
# ---------------------------------------------------------------------------


def _user_aliases(tmp_path: Path, body: str) -> Path:
    toml_file = tmp_path / "models.toml"
    toml_file.write_text(f'[aliases.budgeted]\nprofile = "openrouter"\nmodel = "x/y"\n{body}\n')
    return toml_file


def test_max_output_tokens_is_read_back(tmp_path: Path) -> None:
    toml_file = _user_aliases(tmp_path, "max_output_tokens = 4096")

    with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
        assert model_max_output_tokens("budgeted") == 4096


@pytest.mark.parametrize("raw", ["0", "-1", '"4096"', "4096.0", "true"])
def test_invalid_max_output_tokens_is_rejected(
    tmp_path: Path, raw: str, caplog: pytest.LogCaptureFixture
) -> None:
    toml_file = _user_aliases(tmp_path, f"max_output_tokens = {raw}")

    with (
        patch("squadron.models.aliases.models_toml_path", return_value=toml_file),
        caplog.at_level("WARNING", logger="squadron.models.aliases"),
    ):
        assert model_max_output_tokens("budgeted") is None
    assert any(
        "Skipping max_output_tokens for alias 'budgeted'" in r.getMessage() for r in caplog.records
    )


def test_max_output_tokens_is_none_when_unset(tmp_path: Path) -> None:
    toml_file = _user_aliases(tmp_path, "")

    with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
        assert model_max_output_tokens("budgeted") is None
        assert model_max_output_tokens("no-such-alias") is None
        assert model_max_output_tokens(None) is None


def test_shipped_models_toml_loads_with_budgets() -> None:
    """Slice 924 B5: the built-in file parses and carries OpenRouter budgets."""
    builtin = load_builtin_aliases()

    budgets = [alias.get("max_output_tokens") for alias in builtin.values()]
    assert any(budget is not None for budget in budgets)
    assert all(budget is None or budget >= 1 for budget in budgets)


# ---------------------------------------------------------------------------
# effort (slice 931 D1, D2)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("level", list(Effort))
def test_effort_is_read_back(tmp_path: Path, level: Effort) -> None:
    toml_file = _user_aliases(tmp_path, f'effort = "{level.value}"')

    with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
        assert model_effort("budgeted") is level


@pytest.mark.parametrize("raw", ['"max"', '"minimal"', '"LOW"', "true", "3"])
def test_invalid_effort_is_skipped_with_a_warning(
    tmp_path: Path, raw: str, caplog: pytest.LogCaptureFixture
) -> None:
    toml_file = _user_aliases(tmp_path, f"effort = {raw}")

    with (
        patch("squadron.models.aliases.models_toml_path", return_value=toml_file),
        caplog.at_level("WARNING", logger="squadron.models.aliases"),
    ):
        assert model_effort("budgeted") is None
    messages = [r.getMessage() for r in caplog.records]
    assert any("Skipping effort for alias 'budgeted'" in m and str(toml_file) in m for m in messages)


def test_effort_is_none_when_unset_or_unknown(tmp_path: Path) -> None:
    toml_file = _user_aliases(tmp_path, "")

    with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
        assert model_effort("budgeted") is None
        assert model_effort("no-such-alias") is None
        assert model_effort(None) is None


# The only built-in aliases that pin an effort. Every other built-in leaves it
# unset so the backend default applies; a new fixed-effort alias is added here.
FIXED_EFFORT_BUILTINS = {
    "haiku-xhigh": "xhigh",
    "sonnet-high": "high",
    "sonnet5-high": "high",
    "opus-high": "high",
    "opus5-high": "high",
    "fable-medium": "medium",
    "neon-medium": "medium",
}


def test_only_fixed_effort_builtins_set_effort() -> None:
    with_effort = {
        name: alias["effort"] for name, alias in load_builtin_aliases().items() if "effort" in alias
    }
    assert with_effort == FIXED_EFFORT_BUILTINS


# ---------------------------------------------------------------------------
# effort_levels (slice 958 D3)
# ---------------------------------------------------------------------------


def _write_aliases(tmp_path: Path, body: str) -> Path:
    toml_file = tmp_path / "models.toml"
    toml_file.write_text(body)
    return toml_file


def test_effort_levels_are_read_back(tmp_path: Path) -> None:
    toml_file = _user_aliases(tmp_path, 'effort_levels = ["none", "low"]')

    with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
        assert model_effort_levels("budgeted") == (Effort.none, Effort.low)


@pytest.mark.parametrize("raw", ['"low"', '["hgh"]', '["low", "hgh"]', "[3]"])
def test_invalid_effort_levels_are_skipped_whole_with_a_warning(
    tmp_path: Path, raw: str, caplog: pytest.LogCaptureFixture
) -> None:
    toml_file = _user_aliases(tmp_path, f"effort_levels = {raw}")

    with (
        patch("squadron.models.aliases.models_toml_path", return_value=toml_file),
        caplog.at_level("WARNING", logger="squadron.models.aliases"),
    ):
        assert "effort_levels" not in load_user_aliases()["budgeted"]
    (message,) = [r.getMessage() for r in caplog.records]
    assert "Skipping effort_levels for alias 'budgeted'" in message
    assert str(toml_file) in message
    assert "none, low, medium, high, xhigh" in message


@pytest.mark.parametrize(("body", "expected"), [("effort_levels = []", ()), ("", None)])
def test_empty_effort_levels_differ_from_absent(
    tmp_path: Path, body: str, expected: tuple[Effort, ...] | None
) -> None:
    toml_file = _user_aliases(tmp_path, body)

    with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
        assert model_effort_levels("budgeted") == expected


def test_effort_levels_come_from_another_alias_of_the_model(tmp_path: Path) -> None:
    """The alias's own list, else the user's file, else the shipped one."""
    toml_file = _write_aliases(
        tmp_path,
        """
[aliases.plain-sonnet]
profile = "sdk"
model = "claude-sonnet-5-6"

[aliases.my-glm]
profile = "openrouter"
model = "z-ai/glm-5.3"
effort_levels = ["medium"]

[aliases.my-other-glm]
profile = "openrouter"
model = "z-ai/glm-5.3"
""",
    )

    with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
        shipped = load_builtin_aliases()
        assert model_effort_levels("plain-sonnet") == shipped["sonnet"].get("effort_levels")
        assert model_effort_levels("my-other-glm") == (Effort.medium,)
        assert model_effort_levels("z-ai/glm-5.3") == (Effort.medium,)
        assert model_effort_levels("glm53") == (Effort.low, Effort.high)


def test_a_user_alias_that_hides_a_shipped_one_keeps_the_shipped_levels(tmp_path: Path) -> None:
    toml_file = _write_aliases(
        tmp_path, '[aliases.glm54]\nprofile = "openrouter"\nmodel = "z-ai/glm-5.4"\n'
    )

    with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
        assert model_effort_levels("glm54") == (Effort.low, Effort.high)


def test_effort_levels_of_an_id_no_alias_has_are_unknown() -> None:
    assert model_effort_levels("claude-sonnet-5-6") is not None
    assert model_effort_levels("no/such-model") is None


def test_effort_refusal_texts(tmp_path: Path) -> None:
    toml_file = _write_aliases(
        tmp_path,
        """
[aliases.some]
profile = "openrouter"
model = "x/some"
effort_levels = ["none", "low"]

[aliases.nothing]
profile = "openrouter"
model = "x/nothing"
effort_levels = []

[aliases.unknown]
profile = "openrouter"
model = "x/unknown"
""",
    )

    with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
        assert effort_refusal("some", Effort.none) is None
        assert effort_refusal("some", Effort.low) is None
        assert (
            effort_refusal("some", Effort.high)
            == "some (x/some) does not take effort 'high'; it takes none, low"
        )
        assert effort_refusal("nothing", Effort.low) == "nothing (x/nothing) takes no effort level"
        assert effort_refusal("unknown", Effort.low) == (
            "squadron does not know which effort levels unknown (x/unknown) takes; "
            f"set effort_levels on an alias of that model in {toml_file}"
        )


def test_shipped_effort_levels_are_valid_and_agree(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level("WARNING", logger="squadron.models.aliases"):
        builtin = load_builtin_aliases()
    assert caplog.records == []

    by_model: dict[str, set[tuple[Effort, ...] | None]] = {}
    for name, alias in builtin.items():
        levels = alias.get("effort_levels")
        by_model.setdefault(alias["model"], set()).add(levels)
        if "effort" in alias:
            assert alias["effort"] in (levels or ()), name
    assert {model: lists for model, lists in by_model.items() if len(lists) > 1} == {}


# ---------------------------------------------------------------------------
# require_known_model (#175)
# ---------------------------------------------------------------------------


@pytest.fixture
def glm_alias(tmp_path: Path):
    """A user models.toml that defines the glm-flash-low alias."""
    toml_file = tmp_path / "models.toml"
    toml_file.write_text(
        '[aliases]\nglm-flash-low = { profile = "openrouter", model = "z-ai/glm-flash" }\n'
    )
    with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
        yield


def test_require_known_model_passes_alias(glm_alias: None) -> None:
    require_known_model("glm-flash-low", profile_source=False)


def test_require_known_model_passes_literal_model_id(glm_alias: None) -> None:
    require_known_model("z-ai/glm-flash", profile_source=False)


def test_require_known_model_passes_with_profile_source(glm_alias: None) -> None:
    require_known_model("some-unlisted-model", profile_source=True)


def test_require_known_model_rejects_unknown_without_profile(glm_alias: None) -> None:
    with pytest.raises(UnknownModelAliasError) as excinfo:
        require_known_model("some-unlisted-model", profile_source=False)
    assert excinfo.value.name == "some-unlisted-model"
    assert "unknown model alias 'some-unlisted-model'" in str(excinfo.value)


def test_require_known_model_suggests_close_match(glm_alias: None) -> None:
    with pytest.raises(UnknownModelAliasError) as excinfo:
        require_known_model("glm-flash-low.", profile_source=False)
    assert "glm-flash-low" in excinfo.value.close_matches
    assert str(excinfo.value) == (
        "unknown model alias 'glm-flash-low.'; did you mean: "
        f"{', '.join(excinfo.value.close_matches)}? "
        "If this is a literal model ID, set a profile."
    )


def test_require_known_model_omits_suggestion_without_close_match(glm_alias: None) -> None:
    with pytest.raises(UnknownModelAliasError) as excinfo:
        require_known_model("zzzzzzzzzzzzzzzz", profile_source=False)
    assert excinfo.value.close_matches == []
    assert "did you mean" not in str(excinfo.value)


# OpenRouter counts max_tokens against the context window (input + max_tokens must fit) and
# against the key's affordable credit. A cap near a 1M window fails any prompt over ~100k
# tokens with HTTP 400 (seen on glm53 in the review-recall benchmark). Half the largest
# window we use leaves room for input on every packaged model.
OUTPUT_CAP_CEILING = 524_288


def test_builtin_output_caps_leave_room_for_input() -> None:
    too_large = {
        name: alias["max_output_tokens"]
        for name, alias in load_builtin_aliases().items()
        if alias.get("max_output_tokens", 0) > OUTPUT_CAP_CEILING
    }
    assert too_large == {}
