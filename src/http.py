"""Polite HTTP access with raw-response archiving.

Every response the audit relies on is written to data/raw/<snapshot>/<source>/
so the published dataset can be traced back to what each source returned.
"""

import hashlib
import json
import time
from pathlib import Path

import requests

RETRY_STATUSES = {429, 500, 502, 503, 504}


class Client:
    def __init__(self, user_agent, raw_dir, min_interval=1.0, max_tries=5):
        self.session = requests.Session()
        self.session.headers["User-Agent"] = user_agent
        self.raw_dir = Path(raw_dir)
        self.min_interval = min_interval
        self.max_tries = max_tries
        self._last = 0.0

    def get(self, source, url, params=None, headers=None):
        """GET with throttling and backoff; saves the body under raw_dir/source."""
        for attempt in range(self.max_tries):
            wait = self.min_interval - (time.monotonic() - self._last)
            if wait > 0:
                time.sleep(wait)
            self._last = time.monotonic()
            try:
                resp = self.session.get(url, params=params, headers=headers, timeout=90)
            except requests.exceptions.Timeout:
                if attempt == self.max_tries - 1:
                    raise
                time.sleep(2 ** (attempt + 2))
                continue
            if resp.status_code not in RETRY_STATUSES:
                break
            retry_after = resp.headers.get("Retry-After")
            time.sleep(int(retry_after) if retry_after and retry_after.isdigit() else 2 ** (attempt + 2))
        resp.raise_for_status()
        self._archive(source, resp)
        return resp

    def _archive(self, source, resp):
        key = hashlib.sha256(resp.url.encode()).hexdigest()[:16]
        out = self.raw_dir / source
        out.mkdir(parents=True, exist_ok=True)
        ext = "json" if "json" in resp.headers.get("Content-Type", "") else "txt"
        (out / f"{key}.{ext}").write_bytes(resp.content)
        with open(out / "index.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"url": resp.url, "file": f"{key}.{ext}", "status": resp.status_code}) + "\n")
