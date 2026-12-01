"""Check that this computer can reach every source the audit uses.

    python -m src.check_connectivity
"""

import socket

import requests
import yaml
from pathlib import Path

from .credentials import tmdb_key

UA = yaml.safe_load(open(Path(__file__).resolve().parent.parent / "config" / "audit.yaml", encoding="utf-8"))["user_agent"]

CHECKS = [
    ("Wikidata SPARQL", "https://query.wikidata.org/sparql?query=ASK%7B%7D&format=json"),
    ("TMDB API", "https://api.themoviedb.org/3/configuration"),
    ("Wayback Machine", "https://archive.org/wayback/available?url=example.com"),
]


def main():
    key = tmdb_key()
    ok = True
    for name, url in CHECKS:
        try:
            status = requests.get(url, timeout=20, headers={"User-Agent": UA}, params={"api_key": key}
                                  if "themoviedb" in url else None).status_code
            good = status == 200
            note = " (reachable, but TMDB_API_KEY is missing or invalid)" if status == 401 else ""
            print(f"{'OK ' if good else 'FAIL'} {name}: HTTP {status}{note}")
            ok &= good
        except requests.RequestException as e:
            print(f"FAIL {name}: {e.__class__.__name__}")
            ok = False
    try:
        socket.create_connection(("lx2.loc.gov", 210), timeout=20).close()
        print("OK  Library of Congress SRU (lx2.loc.gov:210)")
    except OSError as e:
        print(f"FAIL Library of Congress SRU (lx2.loc.gov:210): {e}")
        ok = False
    print("\nAll sources reachable." if ok else "\nSome sources are unreachable; see above.")


if __name__ == "__main__":
    main()
