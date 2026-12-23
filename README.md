# Pahang Personas

**Dialect-aware synthetic personas for Pahang, Malaysia.** A small, reproducible, stdlib-only dataset grounded in official DOSM statistics and source-linked Pahang Malay terms.

- **3,000** synthetic persona rows
- **35 columns** — six persona narratives plus demographics, geography, skills, goals and Pahang dialect profile
- **11 Pahang districts**, all 14 adult age bands (20+), six DOSM ethnicity categories
- **0–4 source-linked Pahang Malay terms** per row, drawn from [`pahang-dialect` v0.2.0](https://github.com/Adeeb5/pahang-dialect/releases/tag/v0.2.0)
- **Every row** marked `synthetic: true` and `generation_method: "rule-based-template-v1"`

**Hugging Face dataset:** https://huggingface.co/datasets/AdeebMY/pahang-personas

> [!IMPORTANT]
> This dataset is **synthetic and template-generated**. It does not describe real people, is **not native-speaker validated**, and is **not** an LLM-generated corpus. Please read [Limitations](#limitations) before using it.

## Why this exists

NVIDIA's [`Nemotron-Personas-Malaysia`](https://huggingface.co/datasets/nvidia/Nemotron-Personas-Malaysia) (150k synthetic rows, CC BY 4.0) showed that DOSM-grounded synthetic personas can support Malaysian LLM evaluation and data work. This project is an **independent, smaller, dialect-aware complement** focused on Pahang:

| | Nemotron-Personas-Malaysia | Pahang Personas |
|---|---|---|
| Scope | Malaysia | Pahang only |
| Rows | 150,000 | 3,000 |
| Grounding | DOSM statistics | DOSM 2025 population cells + district indicators |
| Dialect layer | — | Pahang Malay usage level, domains and source-linked terms |
| Generation | synthetic personas | deterministic rule-based templates (not an LLM) |
| License | CC BY 4.0 | CC-BY-SA-4.0 (combined data); MIT (code) |

This repository does **not** redistribute or derive from the NVIDIA file. It reads DOSM/OpenDOSM files directly.

## Files

| Path | What it is |
|---|---|
| `data/pahang_personas.jsonl` | Main dataset, 3,000 rows, UTF-8 JSON Lines |
| `data/pahang_personas.csv` | Same rows as CSV (JSON-encoded list columns) |
| `data/pahang_personas_sample.jsonl` | First 12 rows for quick inspection |
| `data/schema.json` | Field definitions, enums and grounding notes |
| `data/sources.json` | Source URLs, revisions, licenses and SHA-256 hashes |
| `data/assumptions.json` | Every heuristic and town weight used by the generator |
| `raw/` | Downloaded subset of source files used by `generate` |
| `src/pahang_personas/` | Stdlib-only Python 3.11+ package and CLI |
| `tests/` | 22 `unittest` tests |

## Quick start

No dependencies beyond Python 3.11+:

```bash
PYTHONPATH=src python3 -m pahang_personas stats
PYTHONPATH=src python3 -m pahang_personas validate
PYTHONPATH=src python3 -m pahang_personas show --index 0
PYTHONPATH=src python3 -m pahang_personas generate --n 3000 --seed 20261223
```

Or install the package:

```bash
python3 -m pip install -e .
pahang-personas stats
```

Loading in Python:

```python
import json

with open("data/pahang_personas.jsonl", encoding="utf-8") as f:
    rows = [json.loads(line) for line in f]

row = rows[0]
print(row["persona"])
print(row["dialect_usage_level"])
print(json.loads(row["pahang_dialect_terms"])[:2])
```

## What is in a row?

The 35 columns follow the six-persona layout familiar from Nemotron-Personas-Malaysia, with Pahang-specific extensions:

**Persona narratives** — `professional_persona`, `sports_persona`, `arts_persona`, `travel_persona`, `culinary_persona`, `persona`, `cultural_background`, `skills_and_expertise`, `hobbies_and_interests`, `career_goals_and_ambitions` (plus JSON list variants for skills and hobbies).

**Demographics** — `sex`, `age`, `marital_status`, `education_level`, `occupation`, `labour_status`, `ethnicity_code`, `citizenship_status`.

**Geography** — `region`, `state`, `district`, `city`, `postcode`, `country`.

**Dialect layer** — `dialect_usage_level` (`utama`, `kerap`, `sederhana`, `terhad`, `tiada`), `dialect_domains`, `dialect_profile`, `pahang_dialect_terms` (JSON array), `dialect_terms_source`.

**Provenance** — `uuid`, `synthetic`, `generation_method`, `dosm_reference_year`.

There is deliberately **no name field**, following the Nemotron-Personas-Malaysia pattern. A postcode identifies a Pahang locality from the data.gov.my postcode dictionary; it is **not** a home address.

### Dialect example

```json
{
  "dialect_usage_level": "sederhana",
  "dialect_domains": "[\"jiran\", \"keluarga\"]",
  "dialect_profile": "Memahami dan menggunakan Pahang Malay secara sederhana dalam domain jiran, keluarga; ...",
  "pahang_dialect_terms": "[{\"id\": \"pd-lex-033\", \"term\": \"nyeraya\", \"standard_malay\": \"suruh\", \"english\": \"to order; to tell someone to do something\", \"kind\": \"lexicon\", \"source_ids\": [\"enwiki-pahang-malay\"], \"license\": \"CC-BY-SA-4.0\"}]"
}
```

Terms are copied verbatim from the pinned Rumi subset of `pahang-dialect` v0.2.0. No new dialect forms are invented.

## How rows are generated

Deterministically, with `python3` stdlib only and seed `20261223`:

1. **Population cells.** Adult counts (20–24 through 85+) by district × sex × age band × ethnicity come from DOSM `population_district.csv` (date `2025-01-01`).
2. **Largest-remainder allocation.** 3,000 personas are allocated proportionally across cells, so the district/sex/age-band/ethnicity marginals match the official 2025 counts up to rounding.
3. **Locality.** A city in the district is drawn using hand-set town weights in `data/assumptions.json`; a postcode is drawn from that city's data.gov.my postcode list.
4. **Heuristic attributes.** Age, marital status, education, labour status and occupation use documented heuristics. District labour-force and unemployment rates calibrate work status; district GDP sector shares and relative household income shift occupation and education weights.
5. **Dialect layer.** `dialect_usage_level` uses synthetic priors by ethnicity code and age group. Ethnicity is a **weak prior only**; the dataset does not equate ethnicity with dialect ability. The level sets the number of showcased terms: 4 / 3 / 2 / 1 / 0.
6. **Narratives.** Fixed Malay templates and pool selections produce the persona texts. No LLM is called.

The full algorithm and all assumptions are in [`data/assumptions.json`](data/assumptions.json) and [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md). Key point: **only the population-cell allocation is official**; town weights, education, marital status, occupation, labour-status calibration and dialect priors are documented synthetic heuristics.

## Validation

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

The 22 tests check row count, unique UUIDs, schema conformance, exact `allocate_counts` match against DOSM cells, postcode–city membership, source SHA-256 hashes, dialect-term provenance and licensing, determinism, seed sensitivity, and CLI behaviour.

## Limitations

- **Not real people.** Every row is synthetic; do not use the dataset to make claims about any individual.
- **Not native-speaker validated.** Malay narratives are templates written for this project; they have not been reviewed by Pahang native speakers.
- **Not LLM-generated and not LLM-quality richness.** Narratives are formulaic by design. Do not market them as human-written or as an LLM corpus.
- **Ethnicity is aggregate and weak.** `ethnicity_code` mirrors DOSM census categories; dialect priors are modelling assumptions, not findings about language ability. Do not use this dataset for ethnic profiling or hiring decisions.
- **No religion, household income, disability, migration history or household composition fields.**
- **Dialect terms are examples.** A term attached to a row is a showcased, source-linked example, not a claim that the persona uses that term in every situation.
- **Some district indicators are calibration only.** Labour-force, income and GDP variables were used to shape probabilities; they are not copied into rows.

## Sources and licenses

- **Combined dataset:** [CC-BY-SA-4.0](DATA_LICENSE) — because rows embed CC-BY-SA-4.0 Pahang Malay term extracts.
- **Code:** [MIT](LICENSE).
- **Upstream DOSM / data.gov.my components:** CC BY 4.0 (Department of Statistics Malaysia / OpenDOSM; data.gov.my).
- **Pahang Malay terms:** `pahang-dialect` v0.2.0 (CC-BY-SA-4.0), derived from English Wikipedia "Pahang Malay" (rev `1391393208`), Malay Wikipedia "Bahasa Melayu Pahang" (rev `6818820`) and JATMA 2023 Rompin pronoun paper (CC BY 4.0, upstream).

See [`ATTRIBUTION.md`](ATTRIBUTION.md) and [`data/sources.json`](data/sources.json) for exact URLs, revision IDs and SHA-256 hashes.

## Citation

See [`CITATION.cff`](CITATION.cff). If you use the dialect extracts, please also cite [`pahang-dialect`](https://github.com/Adeeb5/pahang-dialect).

## AI disclosure

Code and documentation were written with AI assistance (Claude Code). The dataset content itself is produced by deterministic templates, not an LLM. See [`docs/AI_DISCLOSURE.md`](docs/AI_DISCLOSURE.md).
