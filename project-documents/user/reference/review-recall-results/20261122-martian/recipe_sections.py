"""Reads the saved "Recipe" sections (out/<case>-<label>-<n>.md) of slice 953's measurement, for convert.py, e11.py
and e12.py: the rows of the "Disputed" table, and the verify rows of the stage table with their totals.
"""
import collections, re

def _cells(line):
    """A table line's cells, cell escaping undone. A separator follows a space; a pipe inside a cell follows a backslash."""
    return [re.sub(r"\\([\\|\[#])", r"\1", c.strip()) for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]

def _rows(text):
    """One dict per row of every table, keyed by the table's header."""
    columns = None
    for line in text.splitlines():
        cells = _cells(line)
        if not cells:
            columns = None
        elif columns is None:
            columns = cells
        elif not all(set(c) <= set("-") for c in cells):
            yield dict(zip(columns, cells, strict=True))

def disputed_rows(text):
    return [row for row in _rows(text) if "Disputed by" in row]

def verify_rows(text):
    return [row for row in _rows(text) if row.get("Kind") == "verify"]

def _counted(row):
    """(findings the verifier was sent, findings it disputed)."""
    decided = re.fullmatch(r"confirmed (\d+) / disputed (\d+) / undecided (\d+)", row["Findings"])
    if decided:
        confirmed, disputed, undecided = map(int, decided.groups())
        return confirmed + disputed + undecided, disputed
    return int(row["Findings"].removesuffix(" not verified")), 0

def print_verify_totals(texts):
    """Sent and disputed counts and the verify stages' cost; a stage with no call has no cost."""
    stages = [row for text in texts for row in verify_rows(text)]
    depth = lambda row: row["Stage"].count(" > ")
    last = max(map(depth, stages), default=0)  # 0: no verify stage, so every count below is 0
    sent = sum(_counted(r)[0] for r in stages if depth(r) == 1)
    disputed = sum(_counted(r)[1] for r in stages if depth(r) == last)
    listed = sum(len(disputed_rows(text)) for text in texts)
    print(f"sent to the first verifier: {sent}; disputed by every verifier: {disputed}; rows in the Disputed tables: {listed}")
    cost, calls, unpriced, failed = (collections.defaultdict(float), *(collections.Counter() for _ in range(3)))
    for row in stages:
        alias = row["Alias"]
        failed[alias] += row["Outcome"] != "ok"
        calls[alias] += row["Cost"] != "—"
        unpriced[alias] += row["Cost"] == "unpriced"
        cost[alias] += float(row["Cost"][1:]) if row["Cost"].startswith("$") else 0.0
    for alias in calls:
        sent_to = sum(_counted(r)[0] for r in stages if r["Alias"] == alias)
        print(f"  {alias:10} findings {sent_to:4}  calls {calls[alias]:4}  cost ${cost[alias]:.2f}  unpriced {unpriced[alias]}  failed stages {failed[alias]}")
    print(f"  all verify stages: ${sum(cost.values()):.2f}")
