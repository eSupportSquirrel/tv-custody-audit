# Running the audit on your own computer

The audit is meant to run from an ordinary home or office computer. One source,
the Library of Congress catalog, is only reachable for machines on port 210,
which many cloud environments block. Everything runs the same way on macOS,
Linux and Windows.

## 1. One-time setup

Install Python 3.11 or later and Git, then:

```bash
git clone https://github.com/eSupportSquirrel/tv-custody-audit.git
cd tv-custody-audit
python -m venv .venv
# macOS / Linux:
source .venv/bin/activate
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

You need a free TMDB API key (themoviedb.org, then Settings > API). You don't
have to set it up in advance: the first command that needs it asks for it,
with hidden input, and offers to save it in a local `.env` file. That file is
git-ignored, so the key is never committed. To set it yourself instead:

```bash
# macOS / Linux:
export TMDB_API_KEY=your_key_here
# Windows (PowerShell):
$env:TMDB_API_KEY = "your_key_here"
```

## 2. Check that every source is reachable

```bash
python -m src.check_connectivity
```

All four lines should read `OK`. If the Library of Congress line fails, your
network blocks port 210; try another network (home connections usually work).

## 3. Run a snapshot

Pick the snapshot date (today's date) and use it for every step:

```bash
python -m src.run --snapshot 2027-01-15
```

That runs all four steps in order: `sample`, `tmdb`, `loc`, `merge`. To run
them one at a time:

```bash
python -m src.run --snapshot 2027-01-15 --steps sample
python -m src.run --snapshot 2027-01-15 --steps tmdb
python -m src.run --snapshot 2027-01-15 --steps loc
```

The `tmdb` and `loc` steps save after every series. If a run is interrupted,
run the same command again and it picks up where it stopped. With about 100
series, expect each of those steps to take several minutes; the scripts pause
between requests on purpose.

## 4. Hand-code and merge

1. Build the coding worksheet and open it in your browser:

   ```bash
   python -m src.worksheet --snapshot 2027-01-15
   ```

   Open `data/manual/worksheet_<snapshot>.html`. Each series has one-click
   searches (Blu-ray.com, Kanopy, Hoopla, Paley, UCLA, Copyright Office) and
   yes/no fields, with pre-filled values marked for you to confirm. At the
   start of each session click "Open coding.csv" and pick
   `data/manual/coding.csv`; click "Save" (or Ctrl+S) as you go. In Chrome
   and Edge, Save writes straight to that file. Other browsers download a
   copy that you save over `data/manual/coding.csv`. The page warns you
   before you close it with unsaved changes, and it keeps a backup copy in
   the browser, but that copy is lost if browser data is cleared. A file
   saved from an older worksheet still opens: rows are matched by
   `wikidata_id`, and series from other snapshots are kept. Follow
   `docs/codebook.md` for the coding rules. Don't open `coding.csv` in
   Excel: it can change the encoding.
2. Merge:

   ```bash
   python -m src.run --snapshot 2027-01-15 --steps merge
   ```

   The final dataset is written to `data/final/audit_<snapshot>.csv`.

## 5. Commit the snapshot

Commit everything under `data/` for that snapshot, including the raw
responses. That is what makes the published results checkable.

```bash
git add data config
git commit -m "Audit snapshot 2027-01-15"
git push
```
