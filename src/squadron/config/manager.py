"""Config loading, merging, and persistence via TOML files."""

from __future__ import annotations

import logging
import shutil
import sys
import tomllib
from pathlib import Path
from typing import Final, cast, overload

import tomli_w

from squadron.config.keys import CHECKS_COMMANDS_KEY, CONFIG_KEYS
from squadron.core.process_runner import (
    ProcessCwdNotFoundError,
    ProcessNotFoundError,
    ProcessTimedOutError,
    SubprocessRunner,
)

_logger = logging.getLogger(__name__)


def _config_dir() -> Path:
    """Return the user config directory, migrating from old path if needed."""
    new_dir = Path.home() / ".config" / "squadron"
    old_dir = Path.home() / ".config" / "orchestration"

    if not new_dir.exists() and old_dir.exists():
        shutil.copytree(old_dir, new_dir)
        (old_dir / "MIGRATED.txt").write_text(
            "Config migrated to ~/.config/squadron/\nThis directory can be safely deleted.\n"
        )
        print(
            "Migrated config from ~/.config/orchestration/ → ~/.config/squadron/",
            file=sys.stderr,
        )

    return new_dir


def user_config_path() -> Path:
    """Return the user-level config file path."""
    return _config_dir() / "config.toml"


#: The project-level config file, at the repository root.
PROJECT_CONFIG_FILE = ".squadron.toml"


def project_config_path(cwd: str = ".") -> Path:
    """Return the project-level config file path."""
    return Path(cwd).resolve() / PROJECT_CONFIG_FILE


def _read_toml(path: Path) -> dict[str, object]:
    """Read a TOML file, returning empty dict if file doesn't exist."""
    if not path.is_file():
        return {}
    with open(path, "rb") as f:
        return dict(tomllib.load(f))


_TRUE_SPELLINGS: Final = frozenset({"true", "yes", "on", "1"})
_FALSE_SPELLINGS: Final = frozenset({"false", "no", "off", "0"})


def _coerce_bool(key: str, raw_value: str) -> bool:
    """Parse a bool leniently: case-insensitive, surrounding whitespace ignored."""
    normalized = raw_value.strip().lower()
    if normalized in _TRUE_SPELLINGS:
        return True
    if normalized in _FALSE_SPELLINGS:
        return False
    accepted = ", ".join(sorted(_TRUE_SPELLINGS | _FALSE_SPELLINGS))
    raise ValueError(f"{key} must be a boolean ({accepted}), got {raw_value!r}")


def _coerce_value(key: str, raw_value: str) -> object:
    """Coerce a string value to the key's declared type."""
    key_def = CONFIG_KEYS[key]
    if key_def.type_ is bool:
        return _coerce_bool(key, raw_value)
    if key_def.type_ is int:
        return int(raw_value)
    if key_def.type_ is float:
        return float(raw_value)
    if key_def.type_ is str:
        return raw_value
    raise ValueError(f"Unsupported config type: {key_def.type_}")


def load_config(cwd: str = ".") -> dict[str, object]:
    """Load merged config: defaults → user config → project config."""
    merged: dict[str, object] = {k: v.default for k, v in CONFIG_KEYS.items()}

    user_path = user_config_path()
    user_data = _read_toml(user_path)
    for k, v in user_data.items():
        if k in CONFIG_KEYS:
            merged[k] = v
        else:
            _logger.warning("Unknown config key '%s' in %s — ignoring", k, user_path)

    project_path = project_config_path(cwd)
    project_data = _read_toml(project_path)
    for k, v in project_data.items():
        if k in CONFIG_KEYS:
            merged[k] = v
        else:
            _logger.warning("Unknown config key '%s' in %s — ignoring", k, project_path)

    return merged


def get_config(key: str, cwd: str = ".") -> object:
    """Get a single config value (merged)."""
    if key not in CONFIG_KEYS:
        raise KeyError(f"Unknown config key: {key}")
    return load_config(cwd)[key]


@overload
def get_typed_config(key: str, type_: type[bool], cwd: str = ".") -> bool: ...
@overload
def get_typed_config(key: str, type_: type[int], cwd: str = ".") -> int: ...
@overload
def get_typed_config(key: str, type_: type[float], cwd: str = ".") -> float: ...
@overload
def get_typed_config(key: str, type_: type[str], cwd: str = ".") -> str: ...
def get_typed_config(
    key: str, type_: type[bool] | type[int] | type[float] | type[str], cwd: str = "."
) -> bool | int | float | str:
    """Get a single config value, validated against ``type_``.

    Raises ``ValueError`` on a type mismatch so both core and CLI callers
    can wrap it in their own domain-appropriate exception — this module
    sits below ``squadron.metrology`` in the import graph and must not
    raise metrology-specific error types.
    """
    value = get_config(key, cwd=cwd)
    if type_ is str:
        if not isinstance(value, str):
            raise ValueError(f"{key} must be a string, got {value!r}")
        return value
    # bool before int: bool is a subclass of int.
    if type_ is bool:
        if not isinstance(value, bool):
            raise ValueError(f"{key} must be a boolean, got {value!r}")
        return value
    if type_ is int:
        if not isinstance(value, int):
            raise ValueError(f"{key} must be an integer, got {value!r}")
        return value
    if not isinstance(value, (int, float)):
        raise ValueError(f"{key} must be a number, got {value!r}")
    return float(value)


def check_positive_int(key: str, value: object) -> int:
    """*value* as the integer ``> 0`` config *key* requires; ``ValueError`` naming *key* if not."""
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{key} must be a positive integer, got {value!r}")
    return value


def get_positive_int_config(key: str, cwd: str = ".") -> int:
    """Get an integer config value that must be ``> 0``; raise ``ValueError`` naming *key*."""
    return check_positive_int(key, get_typed_config(key, int, cwd=cwd))


def get_open_unit_interval_config(key: str, cwd: str = ".") -> float:
    """Get a float config value that must be in ``(0, 1)``; raise ``ValueError`` naming *key*."""
    value = get_typed_config(key, float, cwd=cwd)
    if not 0 < value < 1:
        raise ValueError(f"{key} must be greater than 0 and less than 1, got {value!r}")
    return value


# ``git check-ignore -q`` exits 0 for an ignored path and 1 for any other.
_NOT_IGNORED = 1
_GIT_TIMEOUT_S = 30


def read_check_commands(cwd: str = ".") -> list[str]:
    """The project's check commands (slice 204 D3); empty when none are configured.

    Reads the two files itself, because the merged config would hide which one set the key:
    only the project's own file may, and only when git does not ignore it, so that every
    checkout has the same commands. A project that sets nothing never fails here.

    Raises:
        ValueError: the key or its file is unusable. The message names both.
    """
    user_path = user_config_path()
    if _check_commands_value(user_path) is not None:
        raise ValueError(
            f"{CHECKS_COMMANDS_KEY} is set in {user_path}, where it would run in every project; "
            f"move it to the project's {PROJECT_CONFIG_FILE}"
        )
    path = project_config_path(cwd)
    value = _check_commands_value(path)
    if value is None:
        return []
    items = cast("list[object]", value) if isinstance(value, list) else None
    if items is None or not all(isinstance(item, str) and item.strip() for item in items):
        raise ValueError(
            f"{CHECKS_COMMANDS_KEY} in {path} must be a list of non-empty strings, got {value!r}"
        )
    _refuse_ignored(path)
    return [str(item) for item in items]


def _check_commands_value(path: Path) -> object:
    try:
        data = _read_toml(path)
    except (OSError, ValueError) as exc:  # a TOML or a decoding error is a ValueError
        raise ValueError(f"{CHECKS_COMMANDS_KEY} cannot be read from {path}: {exc}") from exc
    table, _, _ = CHECKS_COMMANDS_KEY.partition(".")
    if table in data:
        # Without quotes TOML reads a dotted key as a table, which no config key is. The
        # commands would be missing without a word.
        raise ValueError(
            f'{path} has a table "{table}"; write the key in quotes: "{CHECKS_COMMANDS_KEY}" = [...]'
        )
    return data.get(CHECKS_COMMANDS_KEY)


def _refuse_ignored(path: Path) -> None:
    """Raise ``ValueError`` when git ignores *path*, or cannot say."""
    argv = ["git", "check-ignore", "-q", path.name]
    try:
        done = SubprocessRunner().run(argv, cwd=str(path.parent), timeout=_GIT_TIMEOUT_S)
    except (ProcessNotFoundError, ProcessCwdNotFoundError, ProcessTimedOutError) as exc:
        raise ValueError(f"{CHECKS_COMMANDS_KEY}: git cannot say if {path} is ignored: {exc}") from exc
    if done.returncode == 0:
        raise ValueError(
            f"{CHECKS_COMMANDS_KEY} is set in {path}, which git ignores, so other checkouts would "
            f"have no checks; remove it from .gitignore and commit the file"
        )
    if done.returncode != _NOT_IGNORED:
        raise ValueError(
            f"{CHECKS_COMMANDS_KEY}: git cannot say if {path} is ignored: {done.stderr.strip()}"
        )


def set_config(
    key: str,
    value: str,
    *,
    project: bool = False,
    cwd: str = ".",
) -> None:
    """Write a config value to the appropriate TOML file.

    Creates the file and parent directories if needed.
    Validates the key name and coerces the value to the declared type.
    """
    if key not in CONFIG_KEYS:
        raise KeyError(f"Unknown config key: {key}")

    coerced = _coerce_value(key, value)

    path = project_config_path(cwd) if project else user_config_path()
    path.parent.mkdir(parents=True, exist_ok=True)

    existing = _read_toml(path)
    existing[key] = coerced

    with open(path, "wb") as f:
        tomli_w.dump(existing, f)


def unset_config(
    key: str,
    *,
    project: bool = False,
    cwd: str = ".",
) -> bool:
    """Remove a config key from the user or project TOML file.

    Returns True if the key was present and removed, False if not found. A key squadron no
    longer knows is removed too, since a file may still have it; one that is not in the
    file either raises ``KeyError``.
    """
    path = project_config_path(cwd) if project else user_config_path()
    existing = _read_toml(path)
    if key not in existing:
        if key not in CONFIG_KEYS:
            raise KeyError(f"Unknown config key: {key}")
        return False

    del existing[key]
    with open(path, "wb") as f:
        tomli_w.dump(existing, f)
    return True


def resolve_config_source(key: str, cwd: str = ".") -> str:
    """Determine which source provides the resolved value for a key.

    Returns "project", "user", or "default".
    """
    if key not in CONFIG_KEYS:
        raise KeyError(f"Unknown config key: {key}")

    project_data = _read_toml(project_config_path(cwd))
    if key in project_data:
        return "project"

    user_data = _read_toml(user_config_path())
    if key in user_data:
        return "user"

    return "default"
