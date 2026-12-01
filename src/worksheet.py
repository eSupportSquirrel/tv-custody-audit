"""Build a clickable hand-coding worksheet for one snapshot.

    python -m src.worksheet --snapshot 2026-12-01

Writes data/manual/worksheet_<snapshot>.html. Open it in a browser: each
series has one-click searches for every hand-coded check and yes/no fields
pre-filled from data/manual/coding.csv. Your answers are kept in the browser
while you work. When done, click "Download coding.csv" and save the file over
data/manual/coding.csv, then run the merge step.

The searches open in your browser for you to read; nothing here scrapes those
sites (several of them disallow automated searches).
"""

import argparse
import csv
import html
import json
from pathlib import Path
from urllib.parse import quote_plus

ROOT = Path(__file__).resolve().parent.parent

SEARCHES = [
    ("Blu-ray.com (Blu-ray)", "https://www.blu-ray.com/search/?quicksearch=1&quicksearch_country=all&section=bluraymovies&quicksearch_keyword={q}"),
    ("Blu-ray.com (DVD)", "https://www.blu-ray.com/search/?quicksearch=1&quicksearch_country=all&section=dvdmovies&quicksearch_keyword={q}"),
    ("Kanopy", "https://www.kanopy.com/en/search?query={q}"),
    ("Hoopla", "https://www.hoopladigital.com/search?q={q}&type=direct"),
    ("Paley Center", "https://www.paleycenter.org/collection?q={q}"),
    ("UCLA Film & TV Archive", "https://search.library.ucla.edu/discovery/search?query=any,contains,{q}&vid=01UCS_LAL:UCLA"),
    ("Copyright Office", "https://publicrecords.copyright.gov/simple-search-dsl?search_text={q}"),
]

# Fields the worksheet edits, with their allowed values ("" = not yet coded).
CHOICES = {
    "physical_release": ["", "yes", "no"],
    "physical_format": ["", "DVD", "Blu-ray", "both"],
    "library_streaming": ["", "yes", "no"],
    "archive_holding": ["", "yes", "no"],
    "copyright_registered": ["", "yes", "no"],
    "library_holding": ["", "yes", "no"],
    "deposit_noted": ["", "yes", "no", "unclear"],
}
TEXT = ["archive_name", "evidence_urls", "notes"]


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build(snapshot):
    snap = ROOT / "data" / "raw" / snapshot
    coding_path = ROOT / "data" / "manual" / "coding.csv"
    with open(coding_path, newline="", encoding="utf-8") as f:
        header = next(csv.reader(f))
    coding = {r["wikidata_id"]: r for r in read_csv(coding_path)}
    tmdb = {r["wikidata_id"]: r for r in read_csv(snap / "tmdb.csv")}

    rows = []
    for s in read_csv(snap / "sample.csv"):
        qid = s["wikidata_id"]
        base = {k: "" for k in header}
        base.update(wikidata_id=qid, title=s["title"])
        base.update(coding.get(qid, {}))
        t = tmdb.get(qid, {})
        rows.append({
            "values": base,
            "service": s["service"], "premiere": s["premiere"], "group": s["group"],
            "streaming": t.get("streaming_providers", ""),
            "buy": t.get("purchase_stores", ""),
            "links": [(name, url.format(q=quote_plus(s["title"]))) for name, url in SEARCHES],
        })

    page = TEMPLATE.replace("__DATA__", json.dumps(
        {"snapshot": snapshot, "header": header, "choices": CHOICES,
         "text": TEXT, "rows": rows}, ensure_ascii=False).replace("</", "<\\/"))
    page = page.replace("__SNAPSHOT__", html.escape(snapshot))
    out = ROOT / "data" / "manual" / f"worksheet_{snapshot}.html"
    out.write_text(page, encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)} ({len(rows)} series)")


TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Coding worksheet __SNAPSHOT__</title>
<style>
:root{--bg:#fff;--fg:#1a1a1a;--muted:#666;--line:#ddd;--card:#f7f7f5;--done:#e6f4ea;--accent:#1a5fb4}
@media (prefers-color-scheme:dark){:root{--bg:#161616;--fg:#eee;--muted:#999;--line:#333;--card:#1f1f1f;--done:#1d3324;--accent:#8ab4f8}}
body{background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,sans-serif;margin:0 auto;max-width:1100px;padding:16px}
header{position:sticky;top:0;background:var(--bg);padding:8px 0;border-bottom:1px solid var(--line);z-index:2;display:flex;flex-wrap:wrap;gap:12px;align-items:center}
h1{font-size:18px;margin:0 auto 0 0}
button{font:inherit;padding:6px 12px;border-radius:6px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer}
button.primary{background:var(--accent);color:#fff;border-color:var(--accent)}
input,select,textarea{font:inherit;color:var(--fg);background:var(--bg);border:1px solid var(--line);border-radius:4px;padding:3px 5px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px;margin:12px 0}
.card.done{background:var(--done)}
.top{display:flex;flex-wrap:wrap;gap:8px;align-items:baseline}
.top b{font-size:16px}.meta{color:var(--muted);font-size:13px}
.links{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}
.links a{color:var(--accent);font-size:13px;border:1px solid var(--line);border-radius:12px;padding:2px 8px;text-decoration:none}
.links a.seen{opacity:.55}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:6px 12px}
.grid label{font-size:12px;color:var(--muted);display:flex;flex-direction:column}
.wide{grid-column:1/-1}
textarea{min-height:34px;width:100%;box-sizing:border-box}
.prefill{font-size:12px;color:#b26a00}
</style></head><body>
<header>
  <h1>Coding worksheet, snapshot __SNAPSHOT__</h1>
  <label>Your initials <input id="who" size="4"></label>
  <label><input type="checkbox" id="hide"> Hide finished</label>
  <span id="count" class="meta"></span>
  <button class="primary" id="dl">Download coding.csv</button>
</header>
<p class="meta">Click each search, record what you find, and paste the page URL into evidence. A row counts as finished once physical release, library streaming and archive holding are all answered. Answers are kept in this browser until you download.</p>
<main id="list"></main>
<script>
const D = __DATA__;
const KEY = "coding-" + D.snapshot;
let saved = {};
try { saved = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) {}
const store = () => { try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch (e) {} };
const who = document.getElementById("who");
who.value = saved.__who || "";
who.oninput = () => { saved.__who = who.value; store(); };
const val = (r, k) => (saved[r.values.wikidata_id] || {})[k] ?? r.values[k] ?? "";
const finished = r => ["physical_release", "library_streaming", "archive_holding"].every(k => val(r, k));

function render() {
  const list = document.getElementById("list"); list.innerHTML = "";
  let n = 0;
  D.rows.forEach(r => {
    const id = r.values.wikidata_id, done = finished(r); if (done) n++;
    if (done && document.getElementById("hide").checked) return;
    const c = document.createElement("div"); c.className = "card" + (done ? " done" : "");
    const pre = (val(r, "coded_by") === "prefill") ? '<span class="prefill">has pre-filled values: confirm</span>' : "";
    c.innerHTML = `<div class="top"><b></b><span class="meta"></span>${pre}</div>
      <div class="meta">Streaming now: ${esc(r.streaming) || "none"} · Buy: ${esc(r.buy) || "none"}</div>
      <div class="links"></div><div class="grid"></div>`;
    c.querySelector("b").textContent = r.values.title;
    c.querySelector(".top .meta").textContent = `${r.service} · premiered ${r.premiere} · ${r.group} · ${id}`;
    const seen = (saved.__seen || {});
    r.links.forEach(([name, url]) => {
      const a = document.createElement("a"); a.href = url; a.target = "_blank"; a.rel = "noopener";
      a.textContent = name; if (seen[id + name]) a.className = "seen";
      a.onclick = () => { saved.__seen = {...(saved.__seen || {}), [id + name]: 1}; store(); a.className = "seen"; };
      c.querySelector(".links").append(a);
    });
    const g = c.querySelector(".grid");
    Object.entries(D.choices).forEach(([k, opts]) => {
      const l = document.createElement("label"); l.textContent = k;
      const s = document.createElement("select");
      opts.forEach(o => s.append(new Option(o || "-", o)));
      s.value = val(r, k); s.onchange = () => set(r, k, s.value);
      l.append(s); g.append(l);
    });
    D.text.forEach(k => {
      const l = document.createElement("label"); l.textContent = k; l.className = k === "archive_name" ? "" : "wide";
      const t = document.createElement("textarea"); t.value = val(r, k); t.onchange = () => set(r, k, t.value);
      l.append(t); g.append(l);
    });
    list.append(c);
  });
  document.getElementById("count").textContent = `${n} of ${D.rows.length} finished`;
}
function esc(s) { return String(s).replace(/[&<>"]/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[ch])); }
function set(r, k, v) {
  const id = r.values.wikidata_id;
  saved[id] = {...(saved[id] || {}), [k]: v, coded_by: who.value || "?", coded_on: new Date().toISOString().slice(0, 10)};
  store(); render();
}
document.getElementById("hide").onchange = render;
document.getElementById("dl").onclick = () => {
  const q = s => /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
  const lines = [D.header.join(",")].concat(D.rows.map(r => D.header.map(k => q(String(val(r, k)))).join(",")));
  const blob = new Blob([lines.join("\n") + "\n"], {type: "text/csv;charset=utf-8"});
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "coding.csv"; a.click();
};
render();
</script></body></html>
"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", required=True)
    build(ap.parse_args().snapshot)
