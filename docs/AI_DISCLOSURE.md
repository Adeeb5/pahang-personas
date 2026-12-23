# AI Disclosure

## Code and documentation

Code, tests and documentation in this repository were written with the assistance of Claude Code (Anthropic). The assistant was used for drafting, editing and test scaffolding. The repository owner reviewed the output and is responsible for the release.

## Dataset content

No LLM generated the dataset rows. All 3,000 rows are produced by the deterministic Python templates in `src/pahang_personas/generate.py`, using:

- official DOSM/OpenDOSM and data.gov.my source files;
- fixed Malay template strings;
- seeded pseudorandom sampling for documentable attributes.

The `generation_method` column is `rule-based-template-v1` on every row, and `synthetic` is `true` on every row.

Pahang Malay terms are not generated. They are copied verbatim from the source-linked `pahang-dialect` v0.2.0 dataset.

## Human review

The template text has **not** been validated by Pahang Malay native speakers. Corrections and community review are welcome; see `CONTRIBUTING.md`.
