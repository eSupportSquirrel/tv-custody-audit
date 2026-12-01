"""Streaming and purchase availability from TMDB's watch-provider data.

TMDB's provider data is supplied by JustWatch. Requires TMDB_API_KEY.
This product uses the TMDB API but is not endorsed or certified by TMDB.
"""

import os

API = "https://api.themoviedb.org/3"


def _key():
    key = os.environ.get("TMDB_API_KEY")
    if not key:
        raise SystemExit("TMDB_API_KEY is not set; see README.")
    return key


def find_tv_id(client, title, premiere_year):
    resp = client.get("tmdb", f"{API}/search/tv",
                      params={"api_key": _key(), "query": title,
                              "first_air_date_year": premiere_year})
    results = resp.json().get("results", [])
    return str(results[0]["id"]) if results else ""


def providers(client, tv_id, region):
    """Return provider names by type (flatrate, buy, rent, ads, free) for one region."""
    resp = client.get("tmdb", f"{API}/tv/{tv_id}/watch/providers",
                      params={"api_key": _key()})
    region_data = resp.json().get("results", {}).get(region, {})
    return {kind: sorted(p["provider_name"] for p in region_data.get(kind, []))
            for kind in ("flatrate", "buy", "rent", "ads", "free")}


def code_availability(row, provider_map, aliases):
    """Fill the availability fields of the codebook from one provider lookup."""
    streaming = provider_map["flatrate"] + provider_map["ads"] + provider_map["free"]
    names = [a.lower() for a in aliases.get(row["service"], [row["service"]])]
    # "max" must match the whole provider name, not e.g. "Cinemax".
    def is_home(provider):
        p = provider.lower()
        return any(p == n or (len(n) > 3 and n in p) for n in names)
    if any(is_home(p) for p in streaming):
        on_home = "yes"
    elif streaming:
        on_home = "moved"
    else:
        on_home = "no"
    return {
        "on_home_service": on_home,
        "streaming_providers": "; ".join(streaming),
        "digital_purchase": "yes" if provider_map["buy"] else "no",
        "purchase_stores": "; ".join(provider_map["buy"]),
    }
