"""Build the comparison sampling frame from Wikidata.

The frame is every item that is an instance of "television series" (Q5398426,
or a subclass), whose original broadcaster (P449) is one of the configured
services and whose start date (P580) falls in the configured years. Series
with a genre (P136) whose English label matches an unscripted pattern are
excluded, as are series whose country of origin (P495) does not include
the configured country. Both filters are applied in Python so what they
exclude is easy to audit; a series with no P495 statement is excluded.
"""

import csv
import random
import re
from collections import defaultdict

SPARQL_URL = "https://query.wikidata.org/sparql"

QUERY = """
SELECT ?series ?seriesLabel ?service (MIN(?start) AS ?premiere) (SAMPLE(?tmdb) AS ?tmdbId)
       (GROUP_CONCAT(DISTINCT ?genreLabel; separator="|") AS ?genres)
       (GROUP_CONCAT(DISTINCT ?country; separator="|") AS ?countries) WHERE {{
  hint:Query hint:optimizer "None".
  VALUES ?service {{ {services} }}
  ?series wdt:P449 ?service;
          wdt:P580 ?start.
  FILTER(YEAR(?start) >= {y0} && YEAR(?start) <= {y1})
  ?series wdt:P31/wdt:P279* wd:Q5398426.
  OPTIONAL {{ ?series wdt:P4983 ?tmdb. }}
  OPTIONAL {{ ?series wdt:P495 ?country. }}
  OPTIONAL {{ ?series wdt:P136 ?genre. ?genre rdfs:label ?genreLabel. FILTER(LANG(?genreLabel) = "en") }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}
GROUP BY ?series ?seriesLabel ?service
"""


def build_query(cfg):
    services = " ".join(f"wd:{qid}" for qid in cfg["services"].values())
    y0, y1 = cfg["premiere_years"]
    return QUERY.format(services=services, y0=y0, y1=y1)


def fetch_frame(client, cfg):
    resp = client.get("wikidata", SPARQL_URL,
                      params={"query": build_query(cfg)},
                      headers={"Accept": "application/sparql-results+json"})
    qid_to_service = {qid: name for name, qid in cfg["services"].items()}
    unscripted = re.compile("|".join(cfg["unscripted_genre_patterns"]), re.I)
    rows = []
    for b in resp.json()["results"]["bindings"]:
        genres = b.get("genres", {}).get("value", "")
        countries = {c.rsplit("/", 1)[1] for c in b.get("countries", {}).get("value", "").split("|") if c}
        if unscripted.search(genres):
            continue
        if cfg.get("country_of_origin") and cfg["country_of_origin"] not in countries:
            continue
        series_qid = b["series"]["value"].rsplit("/", 1)[1]
        service_qid = b["service"]["value"].rsplit("/", 1)[1]
        rows.append({
            "wikidata_id": series_qid,
            "title": b["seriesLabel"]["value"],
            "service": qid_to_service[service_qid],
            "premiere": b["premiere"]["value"][:10],
            "tmdb_id": b.get("tmdbId", {}).get("value", ""),
            "genres": genres,
            "countries": "|".join(sorted(countries)),
        })
    # A series can list two services; keep one row per (series, service).
    rows.sort(key=lambda r: (r["service"], r["wikidata_id"]))
    return rows


def draw_sample(frame, cfg):
    """Equal allocation per service with a fixed seed; sorted input keeps it reproducible."""
    rng = random.Random(cfg["random_seed"])
    by_service = defaultdict(list)
    for row in frame:
        by_service[row["service"]].append(row)
    sample, seen = [], set()
    for service in sorted(by_service):
        pool = [r for r in by_service[service] if r["wikidata_id"] not in seen]
        for row in rng.sample(pool, min(cfg["sample_per_service"], len(pool))):
            seen.add(row["wikidata_id"])
            sample.append({**row, "group": "comparison"})
    return sample


def write_csv(rows, path):
    if not rows:
        return
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
