"""Reading a YAML file with the fast parser and the slow parser's error text."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from squadron.core.yaml_file import load_yaml_file
from squadron.data import data_dir

SHIPPED = sorted(data_dir().rglob("*.yaml"))


@pytest.mark.parametrize("path", SHIPPED, ids=lambda p: str(p.relative_to(data_dir())))
def test_a_shipped_file_has_the_value_safe_load_gives(path: Path) -> None:
    assert load_yaml_file(path) == yaml.safe_load(path.read_text(encoding="utf-8"))


def test_a_broken_file_gives_the_error_with_the_offending_line(tmp_path: Path) -> None:
    path = tmp_path / "broken.yaml"
    path.write_text("name: p\nsteps: a: b\n", encoding="utf-8")

    with pytest.raises(yaml.YAMLError) as raised:
        load_yaml_file(path)

    assert "steps: a: b" in str(raised.value)
    assert f'"{path}", line 2' in str(raised.value)


def test_a_control_character_gives_an_error_that_names_the_file(tmp_path: Path) -> None:
    path = tmp_path / "pasted.yaml"
    path.write_text("name: \x1b[31mred\n", encoding="utf-8")

    with pytest.raises(yaml.YAMLError) as raised:
        load_yaml_file(path)

    assert str(path) in str(raised.value)


def test_a_file_that_is_not_utf8_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "latin.yaml"
    path.write_bytes("name: caf\xe9\n".encode("latin-1"))

    with pytest.raises(UnicodeDecodeError):
        load_yaml_file(path)
