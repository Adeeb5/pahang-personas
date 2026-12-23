import csv
import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path

from pahang_personas.dataset import REQUIRED_FIELDS, load_jsonl, validate_records
from pahang_personas.generate import (
    ADULT_AGE_BANDS,
    DISTRICT_CITIES,
    EDUCATION_LEVELS,
    MARITAL_LABELS,
    OCCUPATION_INFO,
    allocate_counts,
    load_population_cells,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "pahang_personas.jsonl"
RAW = ROOT / "raw"
SCHEMA = ROOT / "data" / "schema.json"
SOURCES = ROOT / "data" / "sources.json"
ASSUMPTIONS = ROOT / "data" / "assumptions.json"


class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load_jsonl(DATA)
        cls.seed_terms = {
            json.loads(line)["id"]: json.loads(line)
            for line in (RAW / "pahang-dialect" / "pahang_seed.jsonl")
            .read_text(encoding="utf-8")
            .splitlines()
            if line.strip()
        }
        with (RAW / "dosm" / "postcodes.csv").open(
            newline="", encoding="utf-8"
        ) as handle:
            cls.postcodes = {}
            for row in csv.DictReader(handle):
                if row["state"] == "Pahang":
                    cls.postcodes.setdefault(row["city"], set()).add(row["postcode"])
        cls.sources = json.loads(SOURCES.read_text(encoding="utf-8"))

    def test_dataset_size_and_unique_uuids(self):
        self.assertEqual(len(self.rows), 3000)
        self.assertEqual(len({row["uuid"] for row in self.rows}), 3000)

    def test_all_rows_validate_against_schema_and_seed(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(validate_records(self.rows, RAW, schema), [])

    def test_csv_matches_jsonl(self):
        csv_path = DATA.with_suffix(".csv")
        with csv_path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            self.assertEqual(reader.fieldnames, REQUIRED_FIELDS)
            csv_rows = list(reader)
        self.assertEqual(len(csv_rows), len(self.rows))
        self.assertEqual(
            [row["uuid"] for row in csv_rows], [row["uuid"] for row in self.rows]
        )

    def test_schema_fields_match_required_fields_order(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual([f["name"] for f in schema["fields"]], REQUIRED_FIELDS)

    def test_marginals_match_largest_remainder_allocation(self):
        expected = allocate_counts(load_population_cells(RAW), len(self.rows))
        cells = load_population_cells(RAW)
        expected_counter = Counter()
        for cell, count in zip(cells, expected):
            expected_counter[
                (cell["district"], cell["sex"], cell["age_band"], cell["ethnicity"])
            ] += count
        labels = {"Lelaki": "male", "Perempuan": "female"}
        actual = Counter(
            (
                row["district"],
                labels[row["sex"]],
                next(
                    band
                    for band in ADULT_AGE_BANDS
                    if (
                        row["age"] >= 85
                        if band == "85+"
                        else int(band.split("-")[0])
                        <= row["age"]
                        <= int(band.split("-")[1])
                    )
                ),
                row["ethnicity_code"],
            )
            for row in self.rows
        )
        self.assertEqual(actual, expected_counter)

    def test_all_required_labels_are_used_and_valid(self):
        self.assertEqual(
            {row["marital_status"] for row in self.rows}, set(MARITAL_LABELS)
        )
        self.assertEqual(
            {row["education_level"] for row in self.rows}, set(EDUCATION_LEVELS)
        )
        occupations = {row["occupation"] for row in self.rows}
        self.assertTrue(
            occupations
            <= set(OCCUPATION_INFO) | {"Pesara/Suri Rumah/Tiada pekerjaan/Pelajar"}
        )

    def test_postcode_belongs_to_city(self):
        for row in self.rows:
            self.assertIn(row["postcode"], self.postcodes[row["city"]], row["city"])

    def test_dialect_terms_are_source_linked_and_licensed(self):
        catalog_ids = {source["id"] for source in self.sources["sources"]}
        for row in self.rows:
            terms = json.loads(row["pahang_dialect_terms"])
            if row["dialect_usage_level"] == "tiada":
                self.assertEqual(terms, [])
                continue
            self.assertGreaterEqual(len(terms), 1)
            self.assertLessEqual(len(terms), 4)
            for term in terms:
                self.assertIn(term["id"], self.seed_terms)
                source_term = self.seed_terms[term["id"]]
                self.assertEqual(term["term"], source_term["pahang"])
                self.assertEqual(term["standard_malay"], source_term["standard_malay"])
                self.assertEqual(term["license"], "CC-BY-SA-4.0")
                self.assertTrue(set(term["source_ids"]) <= catalog_ids)

    def test_generation_flags(self):
        for row in self.rows:
            self.assertIs(row["synthetic"], True)
            self.assertEqual(row["generation_method"], "rule-based-template-v1")
            self.assertEqual(row["dosm_reference_year"], 2025)
            self.assertEqual(row["region"], "Wilayah Pantai Timur")
            self.assertEqual(row["state"], "Pahang")
            self.assertEqual(row["country"], "Malaysia")
            self.assertNotIn("name", row)
            self.assertNotIn("religion", row)
            self.assertNotIn("income", row)

    def test_assumptions_match_generator_weights_and_cover_postcodes(self):
        assumptions = json.loads(ASSUMPTIONS.read_text(encoding="utf-8"))
        declared = assumptions["town_weights"]["weights"]
        self.assertEqual(set(declared), set(DISTRICT_CITIES))
        for district, weights in declared.items():
            self.assertAlmostEqual(sum(weights.values()), 1.0, places=9)
            self.assertEqual(weights, DISTRICT_CITIES[district])
            for city in weights:
                self.assertIn(city, self.postcodes, city)

    def test_source_catalog_covers_all_seed_terms(self):
        catalog_ids = {source["id"] for source in self.sources["sources"]}
        seed_source_ids = set()
        for term in self.seed_terms.values():
            seed_source_ids.update(term["source_ids"])
        self.assertTrue(seed_source_ids <= catalog_ids)
        self.assertIn("dosm-population-district-2025", catalog_ids)

    def test_source_hashes_match_raw_files(self):
        checked = 0
        for source in self.sources["sources"]:
            for path_key, hash_key in (
                ("subset_file", "subset_sha256"),
                ("file", "sha256"),
            ):
                if path_key not in source:
                    continue
                path = ROOT / source[path_key]
                self.assertTrue(path.exists(), str(path))
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                self.assertEqual(digest, source[hash_key], source["id"])
                checked += 1
        self.assertGreaterEqual(checked, 7)


if __name__ == "__main__":
    unittest.main()
