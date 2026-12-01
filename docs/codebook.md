# Codebook

One row per series. `wikidata_id` is the key in every file.

## Sample fields (`data/raw/<snapshot>/sample.csv`)

| Field | Meaning |
| --- | --- |
| `wikidata_id` | Wikidata item for the series (removed series without one use `title:<title>` until resolved) |
| `title` | English label in Wikidata |
| `countries` | Country of origin (P495) IDs; the frame keeps only U.S. (Q30) |
| `service` | Original streaming service (Wikidata P449) |
| `premiere` | Earliest start date (P580), YYYY-MM-DD |
| `tmdb_id` | TMDB TV ID, from Wikidata (P4983) or TMDB search |
| `group` | `removed` (documented removal) or `comparison` (random sample) |
| `removal_date`, `removal_source` | Removed group only: month of removal and the source documenting it |

## Automated fields

| Field | Values | Source |
| --- | --- | --- |
| `on_home_service` | yes / no / moved | TMDB watch providers, region US; home service matched via `provider_aliases` in the config |
| `streaming_providers` | provider names | same |
| `digital_purchase` | yes / no | same ("buy") |
| `purchase_stores` | provider names | same |
| `loc_title_matches` | count | LoC catalog SRU, title search |
| `loc_moving_image_candidates` | count | same, MODS type of resource = moving image |
| `loc_physical_candidates` | count of DVD/Blu-ray records | same |
| `loc_candidate_lccns` | LCCNs | same |
| `loc_candidate_summary` | first five candidates | same |

Automated LoC values are **candidates**. A title search can match unrelated works (Westworld the 1973 film, a band called Westworld). They do not count toward the custody score until confirmed by hand.

## Hand-coded fields (`data/manual/coding.csv`)

| Field | Values | Rule |
| --- | --- | --- |
| `physical_release` | yes / no | yes if any season was released on DVD or Blu-ray in any region |
| `physical_format` | DVD / Blu-ray / both | |
| `library_holding` | yes / no | yes if a confirmed LoC catalog record for this series exists |
| `archive_holding` | yes / no | yes if held by the Paley Center or the UCLA Film & Television Archive. LoC holdings count only under `library_holding`, so one LoC record never scores twice |
| `archive_name` | text | |
| `library_streaming` | yes / no | available on Kanopy or Hoopla |
| `copyright_registered` | yes / no | registration found in the Copyright Public Records System |
| `deposit_noted` | yes / no / unclear | record indicates a deposit copy |
| `evidence_urls` | URLs | one per check, Wayback captures preferred |
| `coded_by`, `coded_on` | initials, date | `prefill` marks a value generated from the raw LoC response and not yet confirmed; replace with your initials once checked |

## Custody score

`custody_score` = number of `yes` values among `physical_release`, `library_holding`, `archive_holding` (0 to 3). A score of 0 means no copy is confirmed outside the rights holder's control.
