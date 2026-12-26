"""Read a YAML file quickly, with PyYAML's full error text when it is broken.

libyaml's parser is much faster than PyYAML's own, but its errors leave out the offending line.
So a file that does not parse is parsed again with PyYAML's own parser, which raises the error the
user sees.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from yaml.reader import ReaderError

# PyYAML has CSafeLoader only when it was built with libyaml; its wheels are.
_FAST_LOADER: Any = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def load_yaml_file(path: Path) -> Any:
    """The value of the YAML file at *path*, as ``yaml.safe_load`` gives it.

    libyaml is slightly more lenient: it may accept a file that ``yaml.safe_load`` refuses.

    Raises ``OSError``, ``UnicodeDecodeError`` or ``yaml.YAMLError``.
    """
    text = path.read_text(encoding="utf-8")
    try:
        return yaml.load(text, Loader=_FAST_LOADER)  # noqa: S506  # a safe loader
    except yaml.YAMLError:
        # PyYAML names the file or shows the line, never both, so the name is put in here.
        try:
            loader = yaml.SafeLoader(text)
        except ReaderError as exc:  # a control character, found before the loader has a name
            exc.name = str(path)
            raise
        loader.name = str(path)
        return loader.get_single_data()
