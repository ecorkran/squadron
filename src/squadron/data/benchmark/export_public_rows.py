"""Write a SWE-bench dataset's rows and its revision as JSON (slice 429 D3).

This script runs inside the harness's own environment (``uv run --with swebench==<version>``),
because the dataset loader and its libraries are not squadron dependencies. It is the only
code that touches the dataset; ``squadron.benchmark.public_harness`` runs it and reads the JSON.

Usage: ``python export_public_rows.py <dataset name> <split> <output path>``

The output is ``{"dataset_name": ..., "split": ..., "revision": <sha>, "rows": [...]}``.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from huggingface_hub import HfApi
from swebench.harness.utils import load_swebench_dataset

ARGUMENT_COUNT = 3


def main(argv: list[str]) -> int:
    if len(argv) != ARGUMENT_COUNT:
        sys.stderr.write(f"usage: {Path(__file__).name} <dataset name> <split> <output path>\n")
        return 2
    dataset_name, split, output_path = argv
    rows = load_swebench_dataset(dataset_name, split)
    revision = HfApi().dataset_info(dataset_name).sha
    if revision is None:
        sys.stderr.write(f"the hub reported no revision for dataset {dataset_name}\n")
        return 1
    payload = {"dataset_name": dataset_name, "split": split, "revision": revision, "rows": rows}
    Path(output_path).write_text(json.dumps(payload), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
