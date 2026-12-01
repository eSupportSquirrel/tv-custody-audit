"""Library of Congress catalog holdings via LoC's documented SRU interface.

LoC exposes its catalog to machines through SRU/Z39.50 at lx2.loc.gov:210.
We search for video recordings whose title matches the series and record
how many catalog records exist and their identifiers, for later review.

Note: port 210 is not reachable from every network (some cloud environments
block it). Run this step from a machine that can reach lx2.loc.gov:210.
"""

import xml.etree.ElementTree as ET

SRU_URL = "http://lx2.loc.gov:210/lcdb"
NS = {"srw": "http://www.loc.gov/zing/srw/",
      "mods": "http://www.loc.gov/mods/v3"}


def search(client, title, max_records=25):
    # Exact-phrase title search; candidates are reviewed by hand before coding.
    query = f'dc.title="{title}" and dc.type="moving image"'
    resp = client.get("loc", SRU_URL, params={
        "version": "1.1", "operation": "searchRetrieve", "query": query,
        "maximumRecords": max_records, "recordSchema": "mods"})
    root = ET.fromstring(resp.content)
    total = int(root.findtext("srw:numberOfRecords", default="0", namespaces=NS))
    records = []
    for mods in root.iter("{http://www.loc.gov/mods/v3}mods"):
        records.append({
            "title": " ".join(t.text or "" for t in mods.iter("{http://www.loc.gov/mods/v3}title")).strip(),
            "form": "; ".join(f.text or "" for f in mods.iter("{http://www.loc.gov/mods/v3}form")),
            "lccn": mods.findtext("mods:identifier[@type='lccn']", default="", namespaces=NS),
        })
    return total, records


def code_holdings(total, records):
    """Provisional codes; a human confirms the match in data/manual/loc_review.csv."""
    physical = [r for r in records if any(k in r["form"].lower() for k in ("dvd", "blu-ray", "videodisc"))]
    return {
        "loc_candidate_records": total,
        "loc_candidate_ids": "; ".join(r["lccn"] for r in records if r["lccn"]),
        "loc_physical_candidates": len(physical),
    }
