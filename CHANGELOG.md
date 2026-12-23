# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- Rewrote the Hugging Face dataset card in a Malay, Pahang community voice while
  preserving all technical details and limitations.

## [0.1.0] - 2026-12-23

### Added

- Initial release: 3,000 dialect-aware synthetic Pahang personas in JSONL and
  CSV, with a 12-row sample.
- DOSM 2025 adult population-cell allocation (district x sex x age band x
  ethnicity) by largest remainder.
- Pahang locality and postcode sampling from the data.gov.my postcode dictionary.
- Documented heuristics for marital status, education, labour status, occupation
  and dialect usage, recorded in `data/assumptions.json`.
- Dialect layer with usage level, domains, profile and 0-4 source-linked Rumi
  terms from `pahang-dialect` v0.2.0.
- Stdlib-only Python 3.11+ package and CLI (`stats`, `validate`, `generate`,
  `show`).
- 22 `unittest` tests covering schema, DOSM marginals, postcode membership,
  source hashes, term provenance, determinism and CLI behaviour.
- Documentation: README, data card, methodology, attribution, AI disclosure and
  citation metadata.
- Published to Hugging Face at `AdeebMY/pahang-personas`.
