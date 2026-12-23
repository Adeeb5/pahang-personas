# Contributing

Thanks for helping improve Pahang Personas. Contributions from Pahang Malay speakers, linguists, and data-provenance reviewers are especially welcome.

## Ways to help

- **Corrections from speakers:** report template phrasing that sounds unnatural, mislabels a term, or overstates dialect use. Include the row UUID and the field.
- **Source corrections:** if a source URL, revision ID, license or SHA-256 is wrong, open an issue with the citable evidence.
- **License review:** flag any source whose reuse terms need re-checking.
- **Tests and tooling:** improve validation, add checks for assumptions, or make the CLI more useful.
- **New source-linked terms:** send them to `pahang-dialect` first, with a verifiable source and reuse license; this project only consumes pinned releases of that dataset.

## Ground rules

- Do not invent Pahang Malay forms or silently normalise spellings.
- Every term must carry a source ID and a license compatible with CC-BY-SA-4.0.
- Keep the package stdlib-only and Python 3.11+ compatible.
- Do not add real names, addresses, personal data or claims about real people.
- Keep the synthetic and template-generated nature explicit.
- Do not present the dataset as native-speaker validated or LLM-authored.

## Development setup

```bash
git clone https://github.com/Adeeb5/pahang-personas
cd pahang-personas
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Optional style tools (not runtime dependencies):

```bash
black src tests
ruff check src tests
```

## Changing the data

1. Edit `src/pahang_personas/generate.py` or `data/assumptions.json` deliberately; explain why.
2. Regenerate:

   ```bash
   PYTHONPATH=src python3 -m pahang_personas generate --n 3000 --seed 20261223
   ```

3. Validate and test:

   ```bash
   PYTHONPATH=src python3 -m pahang_personas validate
   PYTHONPATH=src python3 -m unittest discover -s tests -v
   ```

4. Update `DATA_CARD.md`, `data/assumptions.json` and `CHANGELOG.md` if row counts, fields, sources or assumptions change.

## Pull requests

- Keep changes focused.
- Include a test for behaviour changes.
- Note any license or source impact.
- Use the disclosure line requested by the repository's AI policy:
  `Assisted-by: ClaudeCode:claude-sonnet-4-5` when applicable.
