"""Schema and validation helpers for the Pahang persona dataset."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = [
    "uuid",
    "professional_persona",
    "sports_persona",
    "arts_persona",
    "travel_persona",
    "culinary_persona",
    "persona",
    "cultural_background",
    "skills_and_expertise",
    "skills_and_expertise_list",
    "hobbies_and_interests",
    "hobbies_and_interests_list",
    "career_goals_and_ambitions",
    "sex",
    "age",
    "marital_status",
    "education_level",
    "occupation",
    "labour_status",
    "region",
    "state",
    "district",
    "city",
    "postcode",
    "country",
    "ethnicity_code",
    "citizenship_status",
    "dialect_usage_level",
    "dialect_domains",
    "dialect_profile",
    "pahang_dialect_terms",
    "dialect_terms_source",
    "synthetic",
    "generation_method",
    "dosm_reference_year",
]

JSON_LIST_FIELDS = [
    "skills_and_expertise_list",
    "hobbies_and_interests_list",
    "dialect_domains",
]
JSON_OBJECT_LIST_FIELDS = ["pahang_dialect_terms"]

ENUMS = {
    "sex": ["Lelaki", "Perempuan"],
    "marital_status": ["Belum pernah berkahwin", "Berkahwin", "Bercerai", "Balu/Duda"],
    "education_level": [
        "Tiada Pendidikan Formal",
        "Sekolah Rendah",
        "Menengah Rendah",
        "Menengah Atas",
        "Pra Universiti",
        "Program Sijil Kemahiran Khusus dan Teknikal",
        "Tertiari (Sijil/Diploma)",
        "Tertiari (Ijazah/Diploma Lanjutan dan Ke Atas)",
    ],
    "labour_status": ["Bekerja", "Penganggur", "Luar Tenaga Buruh"],
    "region": ["Wilayah Pantai Timur"],
    "state": ["Pahang"],
    "country": ["Malaysia"],
    "ethnicity_code": [
        "bumi_malay",
        "bumi_other",
        "chinese",
        "indian",
        "other_citizen",
        "other_noncitizen",
    ],
    "citizenship_status": ["Warganegara", "Bukan warganegara"],
    "dialect_usage_level": ["utama", "kerap", "sederhana", "terhad", "tiada"],
    "generation_method": ["rule-based-template-v1"],
    "dialect_terms_source": ["pahang-dialect@v0.2.0"],
}

DISTRICTS = [
    "Bentong",
    "Bera",
    "Cameron Highlands",
    "Jerantut",
    "Kuantan",
    "Lipis",
    "Maran",
    "Pekan",
    "Raub",
    "Rompin",
    "Temerloh",
]

OCCUPATIONS = [
    "Pengurus",
    "Profesional",
    "Juruteknik dan Profesional Bersekutu",
    "Pekerja Sokongan Perkeranian",
    "Pekerja Perkhidmatan dan Jualan",
    "Pekerja Mahir Pertanian, Perhutanan dan Perikanan",
    "Pekerja Kemahiran dan Pertukangan",
    "Pengendali Mesin dan Pemasang",
    "Pekerja Asas",
    "Anggota Angkatan Tentera",
    "Pesara/Suri Rumah/Tiada pekerjaan/Pelajar",
]
ENUMS["occupation"] = OCCUPATIONS
ENUMS["district"] = DISTRICTS

DIALECT_TERM_REQUIRED_KEYS = {
    "id",
    "term",
    "standard_malay",
    "english",
    "kind",
    "source_ids",
    "license",
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSON: {exc}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_no}: expected JSON object")
            rows.append(row)
    return rows


def load_csv(path: Path) -> list[dict[str, Any]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _check_json_list(value: Any, field: str, row_index: int) -> list[str]:
    errors: list[str] = []
    if not isinstance(value, str):
        return [f"row {row_index}: {field} must be a JSON string"]
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as exc:
        return [f"row {row_index}: {field} invalid JSON: {exc}"]
    if not isinstance(parsed, list):
        return [f"row {row_index}: {field} must decode to a list"]
    if not all(isinstance(item, str) and item for item in parsed):
        errors.append(f"row {row_index}: {field} must contain non-empty strings")
    return errors


def validate_records(
    records: list[dict[str, Any]],
    raw_dir: Path | None = None,
    schema: dict[str, Any] | None = None,
) -> list[str]:
    errors: list[str] = []
    if schema is not None:
        schema_fields = [f["name"] for f in schema.get("fields", [])]
        if schema_fields != REQUIRED_FIELDS:
            errors.append("schema field order does not match REQUIRED_FIELDS")
    if not records:
        return errors + ["dataset is empty"]
    seen_uuids: set[str] = set()
    valid_term_ids: set[str] | None = None
    if raw_dir is not None:
        seed_path = raw_dir / "pahang-dialect" / "pahang_seed.jsonl"
        if seed_path.exists():
            valid_term_ids = {
                json.loads(line)["id"]
                for line in seed_path.read_text(encoding="utf-8").splitlines()
                if line.strip() and json.loads(line).get("orthography") == "rumi"
            }
    for index, row in enumerate(records):
        missing = [field for field in REQUIRED_FIELDS if field not in row]
        if missing:
            errors.append(f"row {index}: missing fields: {missing}")
            continue
        extra = [field for field in row if field not in REQUIRED_FIELDS]
        if extra:
            errors.append(f"row {index}: unexpected fields: {extra}")
        uid = row["uuid"]
        if not isinstance(uid, str) or not uid:
            errors.append(f"row {index}: uuid must be a non-empty string")
        elif uid in seen_uuids:
            errors.append(f"row {index}: duplicate uuid {uid}")
        else:
            seen_uuids.add(uid)
        age = row["age"]
        if not isinstance(age, int) or isinstance(age, bool) or not 20 <= age <= 95:
            errors.append(f"row {index}: age must be an integer in [20, 95]")
        for field, allowed in ENUMS.items():
            if row[field] not in allowed:
                errors.append(
                    f"row {index}: {field}={row[field]!r} not in allowed values"
                )
        if row["synthetic"] is not True:
            errors.append(f"row {index}: synthetic must be true")
        if row["dosm_reference_year"] != 2025:
            errors.append(f"row {index}: dosm_reference_year must be 2025")
        postcode = row["postcode"]
        if (
            not isinstance(postcode, str)
            or len(postcode) != 5
            or not postcode.isdigit()
        ):
            errors.append(f"row {index}: postcode must be a 5-digit string")
        for field in JSON_LIST_FIELDS:
            errors.extend(_check_json_list(row[field], field, index))
        if not isinstance(row["pahang_dialect_terms"], str):
            errors.append(f"row {index}: pahang_dialect_terms must be a JSON string")
        else:
            try:
                terms = json.loads(row["pahang_dialect_terms"])
            except json.JSONDecodeError as exc:
                errors.append(f"row {index}: pahang_dialect_terms invalid JSON: {exc}")
                terms = None
            if isinstance(terms, list):
                for term in terms:
                    if not isinstance(term, dict):
                        errors.append(f"row {index}: dialect term must be object")
                        continue
                    missing_keys = DIALECT_TERM_REQUIRED_KEYS - set(term)
                    if missing_keys:
                        errors.append(
                            f"row {index}: dialect term missing keys {sorted(missing_keys)}"
                        )
                    if (
                        valid_term_ids is not None
                        and term.get("id") not in valid_term_ids
                    ):
                        errors.append(
                            f"row {index}: dialect term {term.get('id')!r} not in source seed"
                        )
                    if term.get("license") != "CC-BY-SA-4.0":
                        errors.append(
                            f"row {index}: dialect term license must be CC-BY-SA-4.0"
                        )
            elif terms is not None:
                errors.append(
                    f"row {index}: pahang_dialect_terms must decode to a list"
                )
        for field in REQUIRED_FIELDS:
            if isinstance(row[field], str) and not row[field].strip():
                errors.append(f"row {index}: {field} is empty")
    return errors
