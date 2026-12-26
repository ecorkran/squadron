"""Tests for the credential check of a background start (484, Task 8)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.cli.background.credentials import check_profile
from squadron.cli.background.start_failure import StartFailure
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.providers.base import ProfileName

PROFILES = """
[profiles.here]
provider = "openai"
base_url = "http://127.0.0.1:9/v1"
[profiles.there]
provider = "openai"
base_url = "http://models.example/v1"
api_key_env = "THERE_KEY"
[profiles.odd]
provider = "openai"
auth_type = "guess"
"""


@pytest.fixture(autouse=True)
def profiles(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    config = tmp_path / ".config" / "squadron"
    config.mkdir(parents=True)
    (config / "providers.toml").write_text(PROFILES)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    for name in ("OPENAI_API_KEY", "THERE_KEY"):
        monkeypatch.delenv(name, raising=False)


@pytest.mark.parametrize(
    ("profile", "problem"),
    [
        ("there", "no credential found. Set THERE_KEY environment variable."),
        ("nosuch", "Profile 'nosuch' not found. Available profiles: "),
        ("odd", "Unknown auth_type 'guess'"),
    ],
)
def test_a_profile_that_cannot_sign_in(
    profile: str, problem: str, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(StartFailure) as raised:
        check_profile(profile, "the judge")
    assert raised.value.kind is StartFailureKind.MISSING_CREDENTIAL
    assert raised.value.exit_code == 1
    assert raised.value.message.startswith(f"the judge runs with profile '{profile}': {problem}")
    assert "Error: the judge runs with" in capsys.readouterr().out


@pytest.mark.parametrize("profile", ["here", ProfileName.SDK])
def test_a_profile_that_needs_no_key(profile: str) -> None:
    check_profile(profile, "the judge")


def test_a_profile_with_its_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("THERE_KEY", "key")
    check_profile("there", "the judge")
