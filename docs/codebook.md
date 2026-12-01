# Codebook

One row per series. `wikidata_id` is the key in every file.

## Sample fields (`data/raw/<snapshot>/sample.csv`)

| Field | Meaning |
| --- | --- |
| `wikidata_id` | Wikidata item for the series |
| `title` | English label in Wikidata |
| `service` | Original streaming service (Wikidata P449) |
| `premiere` | Earliest start date (P580), YYYY-MM-DD |
| `tmdb_id` | TMDB TV ID, from Wikidata (P4983) or TMDB search |
| `group` | `removed` (documented removal) or `comparison` (random sample) |
| `removal_date`, `removal_source` | Removed group only: month of removal and the source documenting it |

## Automated fields

| Field | Values | Source |
| --- | --- | --- |
| `on_home_service` | yes / no / moved | TMDB watch providers, region US |
| `streaming_providers` | provider names | same |
| `digital_purchase` | yes / no | same ("buy") |
| `purchase_stores` | provider names | same |
| `loc_candidate_records` | count | LoC catalog SRU, title + moving image |
| `loc_candidate_ids` | LCCNs | same |
| `loc_physical_candidates` | count of DVD/Blu-ray records | same |

Automated LoC values are **candidates**. A title search can match unrelated works (Westworld the 1973 film, a band called Westworld). They do not count toward the custody score until confirmed by hand.

## Hand-coded fields (`data/manual/coding.csv`)

| Field | Values | Rule |
| --- | --- | --- |
| `physical_release` | yes / no | yes if any season was released on DVD or Blu-ray in any region |
| `physical_format` | DVD / Blu-ray / both | |
| `library_holding` | yes / no | yes if a confirmed LoC catalog record for this series exists |
| `archive_holding` | yes / no | yes if held by the LoC, the Paley Center, or the UCLA Film & Television Archive |
| `archive_name` | text | |
| `library_streaming` | yes / no | available on Kanopy or Hoopla |
| `copyright_registered` | yes / no | registration found in the Copyright Public Records System |
| `deposit_noted` | yes / no / unclear | record indicates a deposit copy |
| `evidence_urls` | URLs | one per check, Wayback captures preferred |
| `coded_by`, `coded_on` | initials, date | |

## Custody score

`custody_score` = number of `yes` values among `physical_release`, `library_holding`, `archive_holding` (0 to 3). A score of 0 means no copy is confirmed outside the rights holder's control.
