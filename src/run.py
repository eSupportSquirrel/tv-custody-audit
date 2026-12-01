"""Run one snapshot of the custody audit.

    python -m src.run --snapshot 2027-01-15 --steps sample
    python -m src.run --snapshot 2027-01-15 --steps tmdb loc merge

Each step reads and writes files under data/, so steps can run on different
machines. The LoC step needs a network that reaches lx2.loc.gov:210 (most home
connections do; many cloud environments do not). See docs/running-locally.md.
The tmdb and loc steps resume where they left off if interrupted.
"""

import argparse
import csv
from pathlib import Path

import yaml

from . import loc, tmdb, wikidata
from .credentials import tmdb_key
from .http import Client

ROOT = Path(__file__).resolve().parent.parent
STEPS = ("sample", "tmdb", "loc", "merge")


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def row_key(row):
    """Removed series may not have a Wikidata ID yet; fall back to the title."""
    return row["wikidata_id"] or "title:" + row["title"]


def resume(path):
    """Rows already written by an interrupted run, keyed by wikidata_id."""
    return {r["wikidata_id"]: r for r in read_csv(path)} if path.exists() else {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", required=True, help="snapshot date, YYYY-MM-DD")
    ap.add_argument("--steps", nargs="+", choices=STEPS, default=list(STEPS))
    args = ap.parse_args()

    if "tmdb" in args.steps:
        tmdb_key()  # ask up front, not partway through a long run

    cfg = yaml.safe_load(open(ROOT / "config" / "audit.yaml", encoding="utf-8"))
    snap = ROOT / "data" / "raw" / args.snapshot
    snap.mkdir(parents=True, exist_ok=True)
    client = Client(cfg["user_agent"], snap)

    if "sample" in args.steps:
        frame = wikidata.fetch_frame(client, cfg)
        wikidata.write_csv(frame, snap / "frame.csv")
        removed = read_csv(ROOT / "data" / "manual" / "removed_series.csv")
        removed = [{**r, "wikidata_id": row_key(r), "group": "removed"} for r in removed]
        sample = removed + wikidata.draw_sample(frame, cfg)
        wikidata.write_csv(sample, snap / "sample.csv")
        print(f"frame: {len(frame)} series; sample: {len(sample)}")

    if "tmdb" in args.steps:
        done = resume(snap / "tmdb.csv")
        for i, row in enumerate(read_csv(snap / "sample.csv"), 1):
            if row["wikidata_id"] in done:
                continue
            tv_id = row.get("tmdb_id") or tmdb.find_tv_id(client, row["title"], row["premiere"][:4])
            coded = tmdb.code_availability(row, tmdb.providers(client, tv_id, cfg["region"]),
                                         cfg["provider_aliases"]) if tv_id else {}
            done[row["wikidata_id"]] = {"wikidata_id": row["wikidata_id"], "tmdb_id": tv_id, **coded}
            wikidata.write_csv(list(done.values()), snap / "tmdb.csv")
            print(f"tmdb {i}: {row['title']}")

    if "loc" in args.steps:
        done = resume(snap / "loc.csv")
        for i, row in enumerate(read_csv(snap / "sample.csv"), 1):
            if row["wikidata_id"] in done:
                continue
            total, candidates = loc.search(client, row["title"])
            done[row["wikidata_id"]] = {"wikidata_id": row["wikidata_id"], **loc.code_holdings(total, candidates)}
            wikidata.write_csv(list(done.values()), snap / "loc.csv")
            print(f"loc {i}: {row['title']} ({len(candidates)} candidates)")

    if "merge" in args.steps:
        from .merge import merge
        merge(ROOT, args.snapshot)


if __name__ == "__main__":
    main()
