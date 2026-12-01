"""Library of Congress catalog holdings via LoC's documented SRU interface.

LoC exposes its catalog to machines through SRU at lx2.loc.gov:210. This step
is meant to run from a home or office computer: some cloud environments block
port 210. Run `python -m src.check_connectivity` first to confirm access.

For each series we search the catalog by title, keep only records whose MODS
type of resource is "moving image", and record the candidates. Candidates are
not counted until a person confirms them in data/manual/coding.csv, because a
title search also matches unrelated works (a 1973 film, a band, a novel).
"""

import xml.etree.ElementTree as ET

SRU_URL = "http://lx2.loc.gov:210/lcdb"
NS = {"srw": "http://www.loc.gov/zing/srw/",
      "mods": "http://www.loc.gov/mods/v3"}
M = "{http://www.loc.gov/mods/v3}"


def search(client, title, max_records=50):
    """Return (total title matches, moving-image candidate records)."""
    escaped = title.replace('"', '\\"')
    resp = client.get("loc", SRU_URL, params={
        "version": "1.1", "operation": "searchRetrieve",
        "query": f'dc.title="{escaped}"',
        "maximumRecords": max_records, "recordSchema": "mods"})
    root = ET.fromstring(resp.content)
    total = int(root.findtext("srw:numberOfRecords", default="0", namespaces=NS))
    candidates = []
    for mods in root.iter(f"{M}mods"):
        kinds = [t.text or "" for t in mods.iter(f"{M}typeOfResource")]
        if not any("moving image" in k for k in kinds):
            continue
        candidates.append({
            "title": " ".join(t.text or "" for t in mods.iter(f"{M}title")).strip(),
            "form": "; ".join(f.text or "" for f in mods.iter(f"{M}form")),
            "date": mods.findtext(".//mods:dateIssued", default="", namespaces=NS),
            "lccn": mods.findtext("mods:identifier[@type='lccn']", default="", namespaces=NS),
        })
    return total, candidates


def code_holdings(total, candidates):
    """Provisional codes for review; not used in the custody score."""
    physical = [c for c in candidates
                if any(k in c["form"].lower() for k in ("dvd", "blu-ray", "videodisc"))]
    return {
        "loc_title_matches": total,
        "loc_moving_image_candidates": len(candidates),
        "loc_physical_candidates": len(physical),
        "loc_candidate_lccns": "; ".join(c["lccn"] for c in candidates if c["lccn"]),
        "loc_candidate_summary": " || ".join(
            f'{c["title"]} ({c["date"]}; {c["form"]})' for c in candidates[:5]),
    }
