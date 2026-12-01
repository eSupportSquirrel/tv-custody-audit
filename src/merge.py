"""Merge automated and hand-coded fields into the final dataset and score custody.

Custody score (0-3): one point each for a confirmed physical release, a
confirmed library holding, and a confirmed archive holding. Only confirmed
(hand-reviewed) values in data/manual/coding.csv count toward the score.
"""

import csv
from pathlib import Path


def _index(path):
    if not Path(path).exists():
        return {}
    with open(path, newline="", encoding="utf-8") as f:
        return {r["wikidata_id"]: r for r in csv.DictReader(f)}


def custody_score(row):
    return sum(row.get(field, "").strip().lower() == "yes"
               for field in ("physical_release", "library_holding", "archive_holding"))


def merge(root, snapshot):
    snap = Path(root) / "data" / "raw" / snapshot
    sample = _index(snap / "sample.csv")
    tmdb, loc = _index(snap / "tmdb.csv"), _index(snap / "loc.csv")
    manual = _index(Path(root) / "data" / "manual" / "coding.csv")

    rows = []
    for qid, base in sample.items():
        row = {**base, **tmdb.get(qid, {}), **loc.get(qid, {}), **manual.get(qid, {})}
        row["custody_score"] = custody_score(row)
        row["snapshot"] = snapshot
        rows.append(row)

    out = Path(root) / "data" / "final"
    out.mkdir(parents=True, exist_ok=True)
    fields = sorted({k for r in rows for k in r})
    with open(out / f"audit_{snapshot}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to data/final/audit_{snapshot}.csv")
