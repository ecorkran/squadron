"""Blind grading piles: prepare_grade.py PILE_DIR. Per case, flaws.json (the key of ../20261116-mined/grade) and the seven
reviews of this folder's out/ as rNN.json, shuffled with names stripped. map.json (which is which) stays here."""
import json, pathlib, random, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent; MINED = HERE.parent / "20261116-mined"
RUNS = [("opus56-high", 1), ("opus56-high", 2), ("sonnet56-high", 1), ("sonnet56-high", 2), ("opus55-high", 1), ("sonnet55-high", 1), ("haiku55-xhigh", 1)]
piles, rng, mapping = pathlib.Path(sys.argv[1]), random.Random(20261222), {}
for line in (MINED / "cases.tsv").read_text().splitlines():
    cid, _repo, _sha, kind, _doc, _n = line.split("\t")
    pile = piles / cid; pile.mkdir(parents=True, exist_ok=True)
    shutil.copy(MINED / "grade" / cid / "flaws.json", pile / "flaws.json")
    order = RUNS[:]; rng.shuffle(order)
    for n, (label, run) in enumerate(order, 1):
        review = json.loads((HERE / "out" / f"{cid}-{label}-{run}.json").read_text())  # a missing review must fail here
        mapping[f"{cid}/r{n:02d}"] = {"label": label, "run": run, "kind": kind}
        found = [{"i": i, **{k: f.get(k) for k in ("severity", "title", "description", "location")}} for i, f in enumerate(review["findings"]) if f["severity"] != "PASS"]
        (pile / f"r{n:02d}.json").write_text(json.dumps({"review": f"r{n:02d}", "findings": found}, indent=1))
(HERE / "map.json").write_text(json.dumps(mapping, indent=1)); print(len(mapping), "reviews")
