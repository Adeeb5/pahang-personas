# Methodology

Pahang Personas v0.1.0 is generated deterministically by `src/pahang_personas/generate.py`. This document explains what is official, what is heuristic, and how to reproduce the file.

## 1. Population frame and allocation

Input: `raw/dosm/population_district.csv`, date `2025-01-01`, state `Pahang`.

Eligible cells:

- sex: `male`, `female`
- age bands: `20-24`, `25-29`, `30-34`, `35-39`, `40-44`, `45-49`, `50-54`, `55-59`, `60-64`, `65-69`, `70-74`, `75-79`, `80-84`, `85+`
- ethnicity: `bumi_malay`, `bumi_other`, `chinese`, `indian`, `other_citizen`, `other_noncitizen`
- population > 0

For `n = 3000`, each cell gets `floor(n * cell / total)` rows. Remaining seats go to the cells with the largest fractional remainders, breaking ties by district, sex, age band, ethnicity. This reproduces the official marginal distribution up to rounding. `test_marginals_match_largest_remainder_allocation` asserts exact equality against the allocation.

Age is sampled uniformly within a five-year band; the `85+` band is sampled uniformly from 85 to 95.

## 2. Locality and postcode

Input: `raw/dosm/postcodes.csv`, state `Pahang`.

Hand-set weights in `generate.py` (mirrored in `data/assumptions.json`) distribute rows in each district across cities that appear in the postcode dictionary. These weights are **assumptions**, not official sub-district population counts. A postcode is then drawn uniformly from that city's Pahang postcode list.

## 3. Demographic heuristics

All of the following are synthetic heuristics, documented for auditability rather than as estimates:

- **Marital status:** age-band × sex weights; all four labels represented.
- **Education:** eight categories, by broad age group, with a relative-district-income and main-town multiplier for tertiary categories.
- **Labour status:** district LFS labour-force participation and unemployment rates, adjusted by a state-level sex factor; ages 65+ use an assumed 10% labour-force participation. The three statuses are `Bekerja`, `Penganggur`, `Luar Tenaga Buruh`.
- **Occupation:** ten MASCO-style major groups plus `Anggota Angkatan Tentera`, or a non-working placeholder. Weights vary by education, sex and district GDP sector shares. Non-working rows use `Pesara/Suri Rumah/Tiada pekerjaan/Pelajar`.
- **Ethnicity/citizenship:** `citizenship_status` is `Bukan warganegara` only for `other_noncitizen`; all other codes are `Warganegara`.

## 4. Dialect layer

`dialect_usage_level` is one of `utama`, `kerap`, `sederhana`, `terhad`, `tiada`. Priors depend on `ethnicity_code` and broad age group, with small main-city adjustments. Ethnicity is a weak prior only: the dataset does not claim ethnicity determines dialect ability.

Domains are sampled from a fixed set (`keluarga`, `rakan sebaya`, `jiran`, `pasar`, `kedai kopi`, `media sosial`) according to level. The number of showcased terms is:

| Level | Terms |
|---|---:|
| `utama` | 4 |
| `kerap` | 3 |
| `sederhana` | 2 |
| `terhad` | 1 |
| `tiada` | 0 |

Terms are drawn without replacement from the Rumi subset of `raw/pahang-dialect/pahang_seed.jsonl` and copied verbatim (`id`, `term`, `standard_malay`, `english`, `kind`, `source_ids`, `license`). No dialect form is invented or normalised.

## 5. Narratives

Malay narratives are assembled from fixed templates and small pools (`SPORTS_BY_AGE`, `ARTS_POOL`, `TRAVEL_POOL`, `CULINARY_POOL`, occupation work phrases, skills and generic hobbies). No LLM is used. This keeps the dataset reproducible and inspectable, at the cost of formulaic text.

## 6. Determinism

Given the same source files, seed (`20261223`) and code version, `generate_dataset` returns identical rows. The CLI writes:

- `data/pahang_personas.jsonl`
- `data/pahang_personas.csv`
- `data/pahang_personas_sample.jsonl` (first 12 rows)

## 7. What to audit first

1. `data/assumptions.json` for every non-official weight.
2. `raw/dosm/_meta.json` and `data/sources.json` for hashes.
3. `tests/test_dataset.py` for marginal and provenance checks.
4. `_dialect_usage` and `USAGE_WEIGHTS` in `generate.py` for the dialect priors.

## 8. Known weaknesses

- Small district cells (for example, some Cameron Highlands cells) can produce a single row or zero rows after rounding.
- `other_citizen` is a very small cell, so few rows use that code.
- Template pools are reused; narrative diversity is limited.
- Dialect terms are attached independently of occupation, age and specific locality within Pahang.
- The classifier does not model religion, income, disability or migration.
