# Attribution

Pahang Personas combines official Malaysian statistics with open, source-linked Pahang Malay term data. Please preserve the attributions below when reusing the dataset.

## Official statistics — CC BY 4.0

**Department of Statistics Malaysia (DOSM) / OpenDOSM** — https://open.dosm.gov.my/

Used for:

- Population by district, sex, age and ethnicity (`population_district.csv`), 2025-01-01 — adult cell allocation.
- Labour force statistics by district (`lfs_district.csv`) and by state and sex (`lfs_state_sex.csv`) — labour-force calibration.
- Household income by district (`hh_income_district.csv`) — relative district income in education heuristic.
- GDP by district by supply sector, real (`gdp_district_real_supply.csv`) — sector shares in occupation heuristic.

Source URLs and subset SHA-256 hashes are recorded in `data/sources.json`.

## Postcode dictionary — CC BY 4.0

**data.gov.my / Pos Malaysia postcode dictionary** — https://data.gov.my/

Used for:

- Pahang city/locality names and five-digit postcodes (`postcodes.csv`). A postcode identifies a locality, not a household address.

## Pahang Malay terms — CC-BY-SA-4.0

The `pahang_dialect_terms` field reproduces verbatim Rumi entries from **`pahang-dialect` v0.2.0** (commit `b4f6a1a`), released under CC-BY-SA-4.0:

- Repository: https://github.com/Adeeb5/pahang-dialect
- Release: https://github.com/Adeeb5/pahang-dialect/releases/tag/v0.2.0

Upstream sources for those Rumi terms:

1. **Wikipedia (English), "Pahang Malay"**, revision `1391393208` (2026-12-14T01:38:58Z), https://en.wikipedia.org/w/index.php?oldid=1391393208 — CC-BY-SA-4.0.
2. **Wikipedia (Bahasa Melayu), "Bahasa Melayu Pahang"**, revision `6818820` (2026-04-06T17:28:05Z), https://ms.wikipedia.org/w/index.php?oldid=6818820 — CC-BY-SA-4.0.

`pahang-dialect` v0.2.0 also includes Rompin pronoun IPA entries from:

- Junaini Kasdan, Nur Afiqah Azmay & Anis Shahira Shamsuri (2023), "Variasi kata ganti nama diri dalam dialek Melayu, Rompin, Pahang: analisis geolinguistik", *International Journal of the Malay World and Civilisation (JATMA)* 11(1), 31–50, doi:10.17576/jatma-2023-1101-04, CC BY 4.0.

Those IPA entries are **not** included in this repository; only the Rumi subset is used. The source catalog in `data/sources.json` includes the JATMA record for completeness.

## Community references (not redistributed)

Community sources consulted for discovery and corroboration, but **not** copied into this dataset because no explicit reuse license was found:

- [I ♥ PAHANG Facebook page](https://www.facebook.com/ILOVEPAHANG) — a Pahang community fanpage whose public description says it exists to gather Pahang people and uphold "Loghat Pahang". Checked logged-out; post content is login-gated. It is logged in `pahang-dialect`'s `research/source_review.json` as `facebook-ilovepahang`.

## License summary

| Component | License |
|---|---|
| Combined dataset (`data/*.jsonl`, `data/*.csv`) | CC-BY-SA-4.0 |
| Code (`src/`, `tests/`, scripts) | MIT |
| DOSM / OpenDOSM and data.gov.my inputs | CC BY 4.0 |
| Pahang Malay term extracts | CC-BY-SA-4.0 |

The combined dataset is released under CC-BY-SA-4.0 to respect the share-alike condition of the embedded Pahang Malay extracts. The upstream DOSM components remain available under CC BY 4.0 directly from DOSM/OpenDOSM.

## Suggested citation

> Adeeb (2026). *Pahang Personas: Dialect-Aware Synthetic Personas for Pahang, Malaysia* (v0.1.0) [Data set]. https://github.com/Adeeb5/pahang-personas

See `CITATION.cff`.
