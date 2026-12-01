# TV Custody Audit

Data and code for the custody audit in **"Licensed to Disappear: Licensing, First Sale, and the Custody Gap in the Digital Cultural Record."**

The audit asks one question about streaming television: **does any copy of a series exist outside its rights holder's control?** For each series in the sample, it records whether the series is still streaming, whether it can be bought, whether it was released on physical media, and whether any library or archive holds a copy. A series with no copy held outside the rights holder's control is in the *custody gap*.

> **Status:** in development. The snapshot date, sample sizes and results will be filled in when the audit is run.

## What the audit measures

| Field | Values | Source | How it's collected |
| --- | --- | --- | --- |
| On home service | yes / no / moved | TMDB watch providers (JustWatch data) | Automated |
| Digital purchase | yes / no; stores | TMDB watch providers | Automated |
| Physical release | none / DVD / Blu-ray | Library of Congress catalog | Automated candidates, confirmed by hand |
| Library holdings | yes / no | Library of Congress catalog | Automated candidates, confirmed by hand |
| Library streaming | yes / no | Kanopy, Hoopla | Manual |
| Copyright record | registered; deposit noted | U.S. Copyright Office Public Records System | Manual |
| Archive holding | yes / no | Library of Congress; Paley Center; UCLA Film & Television Archive | Manual |

**Custody score (0 to 3):** one point each for a physical release, any library holding, and an archive holding. A score of 0 means the series exists only on its rights holder's terms.

Every check is dated, and each source page is saved to the Internet Archive's Wayback Machine. Anyone can then see what a page showed on the snapshot date, even after catalogs change.

## Sample

Two groups, frozen on one snapshot date:

- **Removed series.** Scripted series documented as removed from their home service (for example, the HBO Max removals of 2022 and the Disney+/Hulu removals of 2023). Each removal is supported by a cited source.
- **Comparison series.** A random sample of scripted, U.S.-origin original series that premiered 2019 to 2023 on major U.S. streaming services. It is drawn from Wikidata with a fixed, recorded random seed.

## Repository layout (planned)

```
config/        sample parameters, random seed, service list
src/           collection scripts (one per source)
data/raw/      raw API responses, by snapshot date
data/manual/   hand-coded fields with evidence links
data/final/    the merged audit dataset (CSV)
docs/          codebook and methods notes
```

## Reproducing the audit

The audit runs from an ordinary computer with Python 3.11 or later. Full
steps for macOS, Linux and Windows are in
[docs/running-locally.md](docs/running-locally.md). In short:

```bash
pip install -r requirements.txt
python -m src.check_connectivity       # asks for a free TMDB key if needed;
                                       # all sources should read OK
python -m src.run --snapshot YYYY-MM-DD
```

The Library of Congress step uses LoC's SRU interface on port 210, which
some cloud environments block, so run it from a home or office network.
Rerunning on a later date produces a new snapshot rather than overwriting the
original. Streaming catalogs change constantly, so the published results
always refer to the snapshot date recorded in `data/final/`.

## Data sources and terms

- **Wikidata** (sample frame): CC0.
- **TMDB** (availability): this product uses the TMDB API but is not endorsed or certified by TMDB. Streaming availability data is provided to TMDB by JustWatch.
- **Library of Congress** catalog data: public domain.

## Licenses

- **Code:** GNU General Public License v3.0 (see `LICENSE`).
- **Data and documentation:** Creative Commons Attribution 4.0 International (CC BY 4.0), except where a source's own terms apply.

## Citation

If you use this code or data, please cite the dataset release on Zenodo (DOI to be added) and the article. See `CITATION.cff`.

## Contact

James Konderla, independent researcher, ORCID [0009-0008-8303-2871](https://orcid.org/0009-0008-8303-2871)
