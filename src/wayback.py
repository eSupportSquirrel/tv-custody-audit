"""Save evidence pages to the Internet Archive's Wayback Machine.

Uses the public Save Page Now endpoint. It is slow and rate-limited, so
captures run as a separate, resumable step after data collection.
"""

SAVE_URL = "https://web.archive.org/save/"


def capture(client, url):
    """Request a capture; return the archived URL if the response gives one."""
    resp = client.get("wayback", SAVE_URL + url)
    location = resp.headers.get("Content-Location", "")
    return f"https://web.archive.org{location}" if location else resp.url
