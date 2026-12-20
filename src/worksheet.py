"""Build a clickable hand-coding worksheet for one snapshot.

    python -m src.worksheet --snapshot 2026-12-01

Writes data/manual/worksheet_<snapshot>.html. Open it in a browser: each
series has one-click searches for every hand-coded check and yes/no fields
pre-filled from data/manual/coding.csv. Use "Open coding.csv" to load your
latest answers and "Save" to write them back (Chrome and Edge write straight to
the file; other browsers download a copy to save over data/manual/coding.csv).
Answers are also kept in the browser as a backup between saves.

Rows are matched by wikidata_id and columns by name, so a file saved from an
older or newer worksheet still opens: series from other snapshots and columns
this page doesn't know are kept and written back unchanged.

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
    coding_rows = read_csv(coding_path)
    coding = {r["wikidata_id"]: r for r in coding_rows}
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

    in_sample = {r["values"]["wikidata_id"] for r in rows}
    others = [r for r in coding_rows if r["wikidata_id"] not in in_sample]

    page = TEMPLATE.replace("__DATA__", json.dumps(
        {"snapshot": snapshot, "header": header, "choices": CHOICES,
         "text": TEXT, "rows": rows, "others": others}, ensure_ascii=False).replace("</", "<\\/"))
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
#status.dirty{color:#b26a00;font-weight:600}
</style></head><body>
<header>
  <h1>Coding worksheet, snapshot __SNAPSHOT__</h1>
  <label>Your initials <input id="who" size="4"></label>
  <label><input type="checkbox" id="hide"> Hide finished</label>
  <span id="count" class="meta"></span>
  <span id="status" class="meta"></span>
  <button id="open">Open coding.csv</button>
  <input type="file" id="file" accept=".csv,text/csv" hidden>
  <button class="primary" id="save" title="Ctrl+S">Save</button>
  <button id="saveas">Save as…</button>
</header>
<p class="meta">Click each search, record what you find, and paste the page URL into evidence. A row counts as finished once physical release, library streaming and archive holding are all answered. Start a session with <b>Open coding.csv</b> (data/manual/coding.csv) and <b>Save</b> often; answers are also kept in this browser as a backup, but that copy can be lost if browser data is cleared.</p>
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
// Columns and out-of-sample rows: from the last opened file if any, else as built.
const header = () => saved.__header || D.header;
const others = () => saved.__others || D.others;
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
      const v = val(r, k);
      opts.concat(opts.includes(v) ? [] : [v]).forEach(o => s.append(new Option(o || "-", o)));
      s.value = v; s.onchange = () => set(r, k, s.value);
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
  saved.__dirty = true; store(); render(); showStatus();
}
document.getElementById("hide").onchange = render;

// ---- CSV in/out ----
function toCSV() {
  const h = header();
  const q = s => /[",\r\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
  const line = get => h.map(k => q(String(get(k) ?? ""))).join(",");
  const lines = [h.join(",")]
    .concat(D.rows.map(r => line(k => val(r, k))))
    .concat(others().map(o => line(k => o[k])));
  return lines.join("\n") + "\n";
}
function parseCSV(text) {
  text = text.replace(/^\uFEFF/, "");
  const rows = []; let row = [], f = "", i = 0, inQ = false;
  while (i < text.length) {
    const c = text[i];
    if (inQ) {
      if (c === '"' && text[i + 1] === '"') { f += '"'; i += 2; continue; }
      if (c === '"') { inQ = false; i++; continue; }
      f += c; i++; continue;
    }
    if (c === '"') { inQ = true; i++; continue; }
    if (c === ",") { row.push(f); f = ""; i++; continue; }
    if (c === "\r" || c === "\n") {
      row.push(f); rows.push(row); row = []; f = "";
      i += (c === "\r" && text[i + 1] === "\n") ? 2 : 1; continue;
    }
    f += c; i++;
  }
  if (f !== "" || row.length) { row.push(f); rows.push(row); }
  return rows.filter(r => r.some(x => x !== ""));
}
function load(text, name) {
  const [h, ...body] = parseCSV(text);
  if (!h || !h.includes("wikidata_id")) throw new Error(name + " has no wikidata_id column; is it coding.csv?");
  const byId = {};
  body.forEach(cells => { const o = {}; h.forEach((k, j) => o[k] = cells[j] ?? ""); if (o.wikidata_id) byId[o.wikidata_id] = o; });
  // Keep the file's column order; add any column this worksheet expects that the file lacks.
  const newHeader = h.concat(D.header.filter(k => !h.includes(k)));
  const mine = new Set(D.rows.map(r => r.values.wikidata_id));
  const keep = {__who: saved.__who, __seen: saved.__seen};
  let matched = 0;
  D.rows.forEach(r => {
    const id = r.values.wikidata_id;
    // Series missing from the file fall back to the values this page was built with.
    if (byId[id]) { keep[id] = byId[id]; matched++; }
  });
  keep.__others = Object.values(byId).filter(o => !mine.has(o.wikidata_id));
  keep.__header = newHeader;
  saved = keep; store(); render();
  return {matched, extra: keep.__others.length, missing: D.rows.length - matched};
}

// ---- file handling: Chrome/Edge write in place; other browsers upload/download ----
const canPick = "showSaveFilePicker" in window;
let handle = null, lastSaved = "";
function showStatus(msg) {
  const el = document.getElementById("status");
  if (msg) lastSaved = msg;
  el.textContent = saved.__dirty ? "Unsaved changes" : lastSaved;
  el.className = saved.__dirty ? "meta dirty" : "meta";
}
function after(info, name) {
  const parts = [`${info.matched} of ${D.rows.length} series from ${name}`];
  if (info.missing) parts.push(`${info.missing} not in the file kept as built`);
  if (info.extra) parts.push(`${info.extra} other series kept for saving back`);
  saved.__dirty = false; store(); showStatus("Opened: " + parts.join("; "));
}
function okToReplace() {
  return !saved.__dirty || confirm("You have unsaved changes. Opening a file replaces them with the file's answers. Continue?");
}
const csvType = [{description: "CSV", accept: {"text/csv": [".csv"]}}];

document.getElementById("open").onclick = async () => {
  if (!okToReplace()) return;
  if (!("showOpenFilePicker" in window)) return document.getElementById("file").click();
  try {
    const [h] = await showOpenFilePicker({types: csvType});
    const f = await h.getFile();
    after(load(await f.text(), f.name), f.name);
    handle = h;
  } catch (e) { if (e.name !== "AbortError") alert(e.message); }
};
document.getElementById("file").onchange = async ev => {
  const f = ev.target.files[0]; ev.target.value = "";
  if (!f) return;
  try { after(load(await f.text(), f.name), f.name); } catch (e) { alert(e.message); }
};
async function save(as) {
  const text = toCSV();
  try {
    if (canPick) {
      if (as || !handle) handle = await showSaveFilePicker({suggestedName: "coding.csv", types: csvType});
      if ((await handle.queryPermission({mode: "readwrite"})) !== "granted" &&
          (await handle.requestPermission({mode: "readwrite"})) !== "granted") throw new Error("Permission to write the file was refused.");
      const w = await handle.createWritable(); await w.write(text); await w.close();
      saved.__dirty = false; store(); showStatus(`Saved to ${handle.name} at ${new Date().toLocaleTimeString()}`);
    } else {
      const a = document.createElement("a");
      a.href = URL.createObjectURL(new Blob([text], {type: "text/csv;charset=utf-8"}));
      a.download = "coding.csv"; a.click(); URL.revokeObjectURL(a.href);
      saved.__dirty = false; store(); showStatus(`Downloaded coding.csv at ${new Date().toLocaleTimeString()}: save it over data/manual/coding.csv`);
    }
  } catch (e) { if (e.name !== "AbortError") alert("Not saved: " + e.message); }
}
document.getElementById("save").onclick = () => save(false);
document.getElementById("saveas").onclick = () => save(true);
document.addEventListener("keydown", e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") { e.preventDefault(); save(false); }
});
window.addEventListener("beforeunload", e => { if (saved.__dirty) { e.preventDefault(); e.returnValue = ""; } });
showStatus(saved.__dirty ? "" : "Tip: Open coding.csv to pick up where you left off");
render();
</script></body></html>
"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", required=True)
    build(ap.parse_args().snapshot)
