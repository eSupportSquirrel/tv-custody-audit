"""Find the TMDB API key, asking for it if it isn't set.

Order: the TMDB_API_KEY environment variable, then a local .env file, then a
prompt (input is hidden). A key typed at the prompt can be saved to .env,
which is git-ignored, so it is never committed.
"""

import getpass
import os
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT / ".env"
VAR = "TMDB_API_KEY"


def _read_env_file():
    if not ENV_FILE.exists():
        return {}
    values = {}
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            name, value = line.split("=", 1)
            values[name.strip()] = value.strip().strip('"').strip("'")
    return values


def _is_valid(key):
    resp = requests.get("https://api.themoviedb.org/3/configuration",
                        params={"api_key": key}, timeout=20)
    return resp.status_code == 200


def _save(key):
    lines = [l for l in (ENV_FILE.read_text().splitlines() if ENV_FILE.exists() else [])
             if not l.strip().startswith(f"{VAR}=")]
    lines.append(f"{VAR}={key}")
    ENV_FILE.write_text("\n".join(lines) + "\n")
    print(f"Saved to {ENV_FILE.name} (git-ignored).")


def tmdb_key():
    """Return a TMDB key and set it in os.environ for the rest of the run."""
    key = os.environ.get(VAR) or _read_env_file().get(VAR)
    if key:
        os.environ[VAR] = key
        return key
    if not sys.stdin.isatty():
        raise SystemExit(f"{VAR} is not set. Set it, or run interactively to be prompted.")

    print("A free TMDB API key is needed (themoviedb.org > Settings > API).")
    for _ in range(3):
        key = getpass.getpass("TMDB API key (input hidden): ").strip()
        if key and _is_valid(key):
            break
        print("That key was not accepted by TMDB. Try again.")
    else:
        raise SystemExit("No valid TMDB key entered.")

    if input("Save it in .env for next time? [y/N] ").strip().lower() == "y":
        _save(key)
    os.environ[VAR] = key
    return key
