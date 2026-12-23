import json
import unittest
from pathlib import Path

from pahang_personas.dataset import validate_records
from pahang_personas.generate import (
    allocate_counts,
    dataset_sha256,
    generate_dataset,
    load_population_cells,
    summarise,
)

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"


class GenerateTests(unittest.TestCase):
    def test_largest_remainder_allocation_sums_to_n(self):
        cells = load_population_cells(RAW)
        for n in (1, 37, 1000, 3000):
            counts = allocate_counts(cells, n)
            self.assertEqual(sum(counts), n)
            self.assertEqual(len(counts), len(cells))
            self.assertTrue(all(isinstance(c, int) and c >= 0 for c in counts))

    def test_generation_is_deterministic_for_same_seed(self):
        rows_a = generate_dataset(RAW, n=60, seed=7)
        rows_b = generate_dataset(RAW, n=60, seed=7)
        self.assertEqual(rows_a, rows_b)
        self.assertEqual(dataset_sha256(rows_a), dataset_sha256(rows_b))

    def test_different_seed_changes_rows(self):
        rows_a = generate_dataset(RAW, n=60, seed=7)
        rows_b = generate_dataset(RAW, n=60, seed=8)
        self.assertNotEqual(dataset_sha256(rows_a), dataset_sha256(rows_b))

    def test_small_generated_batch_validates(self):
        rows = generate_dataset(RAW, n=100, seed=11)
        self.assertEqual(len(rows), 100)
        self.assertEqual(validate_records(rows, RAW), [])
        stats = summarise(rows)
        self.assertEqual(stats["rows"], 100)
        self.assertEqual(stats["unique_uuids"], 100)

    def test_dialect_usage_controls_term_count(self):
        rows = generate_dataset(RAW, n=300, seed=11)
        expected = {"utama": 4, "kerap": 3, "sederhana": 2, "terhad": 1, "tiada": 0}
        for row in rows:
            terms = json.loads(row["pahang_dialect_terms"])
            self.assertEqual(len(terms), expected[row["dialect_usage_level"]])
            self.assertEqual(len({t["id"] for t in terms}), len(terms))

    def test_narratives_do_not_repeat_city_and_district(self):
        rows = generate_dataset(RAW, n=200, seed=11)
        for row in rows:
            if row["city"] == row["district"]:
                self.assertNotIn(f"{row['city']}, {row['district']}", row["persona"])


if __name__ == "__main__":
    unittest.main()
