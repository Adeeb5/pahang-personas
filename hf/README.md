---
license: cc-by-sa-4.0
language:
- ms
pretty_name: Pahang Personas
size_categories:
- 1K<n<10K
tags:
- synthetic-data
- personas
- pahang
- malaysia
- malay
- dialect
- dosm
- tabular
configs:
- config_name: default
  data_files:
  - split: train
    path: pahang_personas.jsonl
---

# Pahang Personas

**Dialect-aware synthetic personas for Pahang, Malaysia.** A small, reproducible dataset grounded in official DOSM statistics and source-linked Pahang Malay terms.

- **3,000** synthetic persona rows
- **35 columns** — six persona narratives plus demographics, geography, skills, goals and a Pahang dialect profile
- **11 Pahang districts**, adult age bands (20–24 through 85+), six DOSM ethnicity categories
- **0–4 source-linked Pahang Malay terms** per row from [`pahang-dialect` v0.2.0](https://github.com/Adeeb5/pahang-dialect/releases/tag/v0.2.0)
- Every row has `synthetic: true` and `generation_method: "rule-based-template-v1"`

> **Important:** this dataset is **synthetic and template-generated**. It does not describe real people, is **not native-speaker validated**, and is **not** an LLM-generated corpus. Read [Limitations](#limitations) before using it.

## Files

| File | Description |
|---|---|
| `pahang_personas.jsonl` | Main dataset, 3,000 rows, UTF-8 JSON Lines |
| `pahang_personas.csv` | Same rows as CSV (list columns stored as JSON strings) |
| `pahang_personas_sample.jsonl` | First 12 rows |
| `schema.json` | Field definitions, enums and grounding notes |
| `sources.json` | Source URLs, revisions, licenses and SHA-256 hashes |
| `assumptions.json` | Every heuristic and town weight used by the generator |
| `DATA_CARD.md` | Full data card |
| `METHODOLOGY.md` | Generation algorithm and what is official vs. heuristic |
| `ATTRIBUTION.md` | Upstream attribution and licensing |
| `AI_DISCLOSURE.md` | AI assistance disclosure |

## Usage

```python
from datasets import load_dataset
import json

ds = load_dataset("AdeebMY/pahang-personas", split="train")
row = ds[0]

print(row["persona"])
print(row["dialect_usage_level"])
print(json.loads(row["pahang_dialect_terms"])[:2])
```

Or with pandas:

```python
import pandas as pd
df = pd.read_json("pahang_personas.jsonl", lines=True)
print(df.shape)  # (3000, 35)
```

List-valued fields such as `pahang_dialect_terms`, `dialect_domains`, `skills_and_expertise` and `hobbies_and_interests` are stored as JSON-encoded strings, so parse them with `json.loads` / `json.loads` or `pd.read_json` after loading.

## What is in a row?

**Persona narratives:** `professional_persona`, `sports_persona`, `arts_persona`, `travel_persona`, `culinary_persona`, `persona`, `cultural_background`, `skills_and_expertise`, `hobbies_and_interests`, `career_goals_and_ambitions`.

**Demographics and geography:** `sex`, `age`, `marital_status`, `education_level`, `occupation`, `labour_status`, `ethnicity_code`, `citizenship_status`, `region`, `state`, `district`, `city`, `postcode`, `country`.

**Dialect layer:** `dialect_usage_level` (`utama`, `kerap`, `sederhana`, `terhad`, `tiada`), `dialect_domains`, `dialect_profile`, `pahang_dialect_terms`, `dialect_terms_source`.

**Provenance:** `uuid`, `synthetic`, `generation_method`, `dosm_reference_year`.

There is deliberately **no name field**. A postcode identifies a Pahang locality from the data.gov.my postcode dictionary; it is **not** a home address.

## How rows are generated

1. **Population cells:** adult counts by district × sex × age band × ethnicity from DOSM `population_district.csv` (2025-01-01).
2. **Largest-remainder allocation:** 3,000 personas allocated proportionally across cells, so the official marginals are preserved up to rounding.
3. **Locality:** city sampled using hand-set weights; postcode drawn from that city's data.gov.my list.
4. **Heuristics:** age, marital status, education, labour status and occupation use documented distributions, calibrated with district labour-force, income and GDP indicators.
5. **Dialect layer:** synthetic priors by ethnicity code and age group; ethnicity is a **weak prior only** and does not determine dialect ability. Usage level sets 4 / 3 / 2 / 1 / 0 showcased terms.
6. **Narratives:** fixed Malay templates and pool selections. No LLM is called.

Only the population-cell allocation is official. Town weights, education, marital status, occupation, labour calibration and dialect priors are documented synthetic heuristics in `assumptions.json`.

## Limitations

- **Not real people.** Every row is synthetic.
- **Not native-speaker validated.** Malay narratives are templates and need community review.
- **Not LLM-generated.** Narratives are formulaic by design.
- **Ethnicity is aggregate and weak.** Do not use for ethnic profiling or high-impact decisions.
- **Dialect terms are examples.** Attachment is random by usage level and does not model actual speaker vocabulary.
- **No religion, income, disability, migration or household fields.**

## Licenses and attribution

- **Combined dataset:** CC-BY-SA-4.0.
- **Code** (GitHub repository): MIT.
- **DOSM / OpenDOSM and data.gov.my inputs:** CC BY 4.0.
- **Pahang Malay term extracts:** CC-BY-SA-4.0, from `pahang-dialect` v0.2.0, derived from English Wikipedia "Pahang Malay" (rev `1391393208`), Malay Wikipedia "Bahasa Melayu Pahang" (rev `6818820`) and, upstream, JATMA 2023 (CC BY 4.0; its IPA entries are not included here).

Community reference (consulted for corroboration, not redistributed because no explicit reuse license was found): [I ♥ PAHANG Facebook page](https://www.facebook.com/ILOVEPAHANG), a Pahang community fanpage for upholding "Loghat Pahang". It is logged as `facebook-ilovepahang` in `pahang-dialect`'s source review.

See `ATTRIBUTION.md` and `sources.json` in this repository for exact URLs, revisions and SHA-256 hashes.

## Links

- **GitHub:** https://github.com/Adeeb5/pahang-personas
- **Release:** https://github.com/Adeeb5/pahang-personas/releases/tag/v0.1.0
- **Dialect dataset:** https://github.com/Adeeb5/pahang-dialect

## Citation

> Adeeb (2026). *Pahang Personas: Dialect-Aware Synthetic Personas for Pahang, Malaysia* (v0.1.0) [Data set]. https://github.com/Adeeb5/pahang-personas

## AI disclosure

Code and documentation were written with AI assistance (Claude Code). Dataset rows are produced by deterministic templates, not an LLM.
