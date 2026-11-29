---
docType: reference
project: squadron
dateCreated: 20261129
dateUpdated: 20261129
status: draft
---

# Dedupe of repeated document reviews by a cheap model (2026-11-29)

A check for slice 435: can a cheap model tell which findings of two runs of one reviewer report the same defect? No new reviews were run. The 43 model calls here are the grouping calls only.

## Data

The 2026-11-22 reading set (`../20261122-reading/`): `haiku-xhigh` on the current templates, runs 1 and 2, on the 43 mined documents. Findings of severity CONCERN or FAIL only: 755 from run 1 and 750 from run 2, 1,505 in all. The labels are that set's `grade/<case>/hits.json`, which link a finding to the keyed flaw it hits. Agent grades, not hand-checked.

## Method

`dedupe_spike.py` gives the model the findings of both runs for one document (label, severity, title, location, whole description) and asks for groups of findings that one fix would settle. The model is plain `haiku` (`claude-haiku-5-5`, `sdk` profile) through `sq _dispatch-run`, told to use no tools. The prompt is in the script.

Scoring uses pairs of one run 1 finding and one run 2 finding where both hit a keyed flaw:

- **Same:** the two hit the same flaw. They should be in one group.
- **Different:** the two hit different flaws and share none. They must not be in one group.

A pair with an unlabeled finding is not scored, because nothing says whether it is a duplicate.

## Result

| | Whole descriptions | Descriptions cut to 700 characters |
|---|---|---|
| Same-flaw pairs merged | 46 of 56 (82%) | 46 of 56 (82%) |
| Different-flaw pairs merged | 0 of 81 | 0 of 81 |
| Findings per document, one run | 17.6 | 17.6 |
| Findings per document, two runs | 35.0 | 35.0 |
| Findings per document, after merging | 23.5 | 23.8 |

The whole-description run made 487 groups: 478 pairs and 9 groups of three. No group held findings from one run only.

For comparison, matching findings by file and nearby line merged 31% of true duplicates in documents (`../20261122-recut/README.md`, "Dedupe").

## Limits

- 137 pairs are scored. Most of the 1,505 findings hit no keyed flaw, so a wrong merge between two unlabeled findings is not measured.
- One grouping call per document, one model, one prompt.
- The labels are agent grades.

## Files

- `dedupe_spike.py`: builds the prompts, calls the model, scores. A reply already in the output directory is reused.
- `replies/`: the 43 replies of the whole-description run. The prompts are rebuilt from the reading set by the script.

To score again from the stored replies, with no model call, run from the repository root:

```bash
mkdir -p /tmp/dedupe-check && cp project-documents/user/reference/review-recall-results/20261129-dedupe/replies/* /tmp/dedupe-check/
python3 project-documents/user/reference/review-recall-results/20261129-dedupe/dedupe_spike.py \
  project-documents/user/reference/review-recall-results/20261122-reading /tmp/dedupe-check claude-haiku-5-5 sdk
```
