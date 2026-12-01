"""Run one snapshot of the custody audit.

    python -m src.run --snapshot 2027-01-15 --steps sample
    python -m src.run --snapshot 2027-01-15 --steps tmdb loc merge

Each step reads and writes files under data/, so steps can run on different
machines (the LoC step needs a network that reaches lx2.loc.gov:210).
"""

import argparse
import csv
from pathlib import Path

import yaml

from . import loc, tmdb, wikidata
from .http import Client

ROOT = Path(__file__).resolve().parent.parent
STEPS = ("sample", "tmdb", "loc", "merge")


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", required=True, help="snapshot date, YYYY-MM-DD")
    ap.add_argument("--steps", nargs="+", choices=STEPS, default=list(STEPS))
    args = ap.parse_args()

    cfg = yaml.safe_load(open(ROOT / "config" / "audit.yaml"))
    snap = ROOT / "data" / "raw" / args.snapshot
    snap.mkdir(parents=True, exist_ok=True)
    client = Client(cfg["user_agent"], snap)

    if "sample" in args.steps:
        frame = wikidata.fetch_frame(client, cfg)
        wikidata.write_csv(frame, snap / "frame.csv")
        removed = read_csv(ROOT / "data" / "manual" / "removed_series.csv")
        sample = [{**r, "group": "removed"} for r in removed] + wikidata.draw_sample(frame, cfg)
        wikidata.write_csv(sample, snap / "sample.csv")
        print(f"frame: {len(frame)} series; sample: {len(sample)}")

    if "tmdb" in args.steps:
        out = []
        for row in read_csv(snap / "sample.csv"):
            tv_id = row.get("tmdb_id") or tmdb.find_tv_id(client, row["title"], row["premiere"][:4])
            coded = tmdb.code_availability(row, tmdb.providers(client, tv_id, cfg["region"])) if tv_id else {}
            out.append({"wikidata_id": row["wikidata_id"], "tmdb_id": tv_id, **coded})
        wikidata.write_csv(out, snap / "tmdb.csv")

    if "loc" in args.steps:
        out = []
        for row in read_csv(snap / "sample.csv"):
            total, records = loc.search(client, row["title"])
            out.append({"wikidata_id": row["wikidata_id"], **loc.code_holdings(total, records)})
        wikidata.write_csv(out, snap / "loc.csv")

    if "merge" in args.steps:
        from .merge import merge
        merge(ROOT, args.snapshot)


if __name__ == "__main__":
    main()
