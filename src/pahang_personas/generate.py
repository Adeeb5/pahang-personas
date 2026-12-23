"""Deterministic, stdlib-only generator for the Pahang persona dataset.

The generator combines:
- official DOSM / OpenDOSM counts for district x sex x age x ethnicity (2025),
- district town/postcode lists from the data.gov.my postcode dictionary,
- district economic and labour indicators,
- source-linked Pahang Malay dictionary entries from pahang-dialect v0.2.0.

Narratives are template-generated. They are not LLM outputs and must not be
presented as native-speaker-authored text.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import uuid
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

SEED = 20261223
N_DEFAULT = 3000
DATASET_VERSION = "0.1.0"
DIALECT_VERSION = "0.2.0"
REFERENCE_YEAR = 2025
GENERATION_METHOD = "rule-based-template-v1"
NAMESPACE = uuid.UUID("a7f8d9e2-5c41-4d6c-9a11-8a7b0f4c2d11")

ADULT_AGE_BANDS = [
    "20-24",
    "25-29",
    "30-34",
    "35-39",
    "40-44",
    "45-49",
    "50-54",
    "55-59",
    "60-64",
    "65-69",
    "70-74",
    "75-79",
    "80-84",
    "85+",
]

ETHNICITY_LABELS = {
    "bumi_malay": "Melayu",
    "bumi_other": "Bumiputera lain",
    "chinese": "Cina",
    "indian": "India",
    "other_citizen": "Warganegara lain",
    "other_noncitizen": "Bukan warganegara",
}

SEX_LABELS = {"male": "Lelaki", "female": "Perempuan"}

# Town weights inside a district are documented heuristics, not official
# population allocations. Main towns receive the largest share; the remainder
# is split among smaller towns in the district's postcode dictionary.
DISTRICT_CITIES: dict[str, dict[str, float]] = {
    "Bentong": {
        "Bentong": 0.60,
        "Karak": 0.20,
        "Genting Highlands": 0.15,
        "Lurah Bilut": 0.05,
    },
    "Bera": {"Bandar Tun Razak": 0.50, "Triang": 0.35, "Kemayan": 0.15},
    "Cameron Highlands": {"Cameron Highlands": 0.70, "Brinchang": 0.30},
    "Jerantut": {"Jerantut": 1.00},
    "Kuantan": {
        "Kuantan": 0.85,
        "Gambang": 0.08,
        "Sungai Lembing": 0.04,
        "Panching": 0.03,
    },
    "Lipis": {"Kuala Lipis": 0.80, "Benta": 0.20},
    "Maran": {"Maran": 0.45, "Bandar Pusat Jengka": 0.40, "Chenor": 0.15},
    "Pekan": {"Pekan": 1.00},
    "Raub": {"Raub": 0.70, "Sungai Ruan": 0.20, "Bukit Fraser": 0.10},
    "Rompin": {"Kuala Rompin": 0.55, "Muadzam Shah": 0.45},
    "Temerloh": {
        "Temerloh": 0.50,
        "Mentakab": 0.30,
        "Kuala Krau": 0.12,
        "Lanchang": 0.08,
    },
}

DISTRICT_CONTEXT = {
    "Bentong": "berhampiran koridor tanah tinggi dan laluan ke Kuala Lumpur",
    "Bera": "terletak dalam kawasan rancangan pertanian dan penempatan FELDA",
    "Cameron Highlands": "terletak di kawasan tanah tinggi yang dikenali dengan pertanian sayur, teh dan pelancongan",
    "Jerantut": "berhampiran pintu masuk Taman Negara dan kawasan pertanian pedalaman",
    "Kuantan": "merupakan pusat pentadbiran negeri dengan kegiatan perkhidmatan, pembuatan dan pesisiran pantai",
    "Lipis": "merupakan kawasan pedalaman dengan kegiatan pertanian dan perkhidmatan tempatan",
    "Maran": "berkait rapat dengan penempatan FELDA Jengka dan kegiatan pertanian",
    "Pekan": "merupakan kawasan bandar diraja dengan kegiatan pembuatan, pertanian dan pesisiran pantai",
    "Raub": "merupakan kawasan pertanian dan tanah tinggi yang terkenal dengan durian serta sejarah perlombongan",
    "Rompin": "merupakan kawasan pesisiran dan pedalaman dengan pertanian, perikanan dan hutan simpan",
    "Temerloh": "merupakan kawasan pertanian dan perkhidmatan di tengah Pahang, terkenal dengan ikan patin",
}

OCCUPATION_INFO: dict[str, dict[str, Any]] = {
    "Pengurus": {
        "work": "mengurus pasukan, belanjawan kecil dan operasi harian di tempat kerja",
        "skills": [
            "kepimpinan pasukan",
            "perancangan operasi",
            "komunikasi",
            "penyelesaian masalah",
        ],
        "goal": "meningkatkan kecekapan operasi dan membangunkan pasukan",
        "style": "biasa membuat keputusan selepas berbincang dengan pasukan",
    },
    "Profesional": {
        "work": "menjalankan kerja profesional yang memerlukan analisis, perancangan dan komunikasi",
        "skills": [
            "analisis maklumat",
            "penulisan laporan",
            "komunikasi profesional",
            "perancangan kerja",
        ],
        "goal": "mendalami kepakaran profesional dan menyumbang kepada hasil kerja bermutu",
        "style": "menyusun kerja secara terancang dan merujuk data sebelum membuat kesimpulan",
    },
    "Juruteknik dan Profesional Bersekutu": {
        "work": "menyokong kerja teknikal, penyelenggaraan dan operasi di tempat kerja",
        "skills": [
            "kemahiran teknikal",
            "penyelenggaraan asas",
            "ketepatan kerja",
            "kerja berpasukan",
        ],
        "goal": "meningkatkan kemahiran teknikal dan mendapat pengiktirafan profesional",
        "style": "teliti dalam mengikut prosedur dan melakukan semakan berkala",
    },
    "Pekerja Sokongan Perkeranian": {
        "work": "mengendalikan rekod, dokumen, jadual dan urusan pentadbiran pejabat",
        "skills": [
            "pengurusan rekod",
            "kemahiran menaip",
            "komunikasi pejabat",
            "perhatian kepada butiran",
        ],
        "goal": "mengekalkan ketepatan rekod dan meningkatkan kecekapan urusan pejabat",
        "style": "teratur dan konsisten dalam mengurus dokumen serta tarikh akhir",
    },
    "Pekerja Perkhidmatan dan Jualan": {
        "work": "berinteraksi dengan pelanggan dan menyediakan perkhidmatan atau produk",
        "skills": [
            "komunikasi pelanggan",
            "jualan asas",
            "pengurusan aduan",
            "kerja dalam pasukan",
        ],
        "goal": "meningkatkan kepuasan pelanggan dan pendapatan melalui perkhidmatan yang baik",
        "style": "mesra dan responsif terhadap keperluan pelanggan",
    },
    "Pekerja Mahir Pertanian, Perhutanan dan Perikanan": {
        "work": "bekerja dalam aktiviti pertanian, perhutanan atau perikanan",
        "skills": [
            "penjagaan tanaman",
            "pengurusan hasil",
            "keselamatan kerja lapangan",
            "pemerhatian cuaca",
        ],
        "goal": "meningkatkan hasil dan mengurus kos pengeluaran dengan lebih cekap",
        "style": "biasa memulakan kerja awal dan menyesuaikan jadual dengan keadaan cuaca",
    },
    "Pekerja Kemahiran dan Pertukangan": {
        "work": "menjalankan kerja kemahiran dan pertukangan menggunakan alat serta bahan",
        "skills": [
            "kemahiran pertukangan",
            "penggunaan alat",
            "keselamatan kerja",
            "kerja tangan yang tepat",
        ],
        "goal": "meningkatkan mutu kerja dan menguasai kemahiran pertukangan yang lebih tinggi",
        "style": "menumpukan perhatian pada mutu kerja dan keselamatan di tempat kerja",
    },
    "Pengendali Mesin dan Pemasang": {
        "work": "mengendalikan mesin atau memasang komponen mengikut prosedur kerja",
        "skills": [
            "pengendalian mesin",
            "pemasangan komponen",
            "keselamatan mesin",
            "kawalan mutu asas",
        ],
        "goal": "mengurangkan sisa kerja dan mengekalkan jadual pengeluaran",
        "style": "memeriksa mesin dan mengikuti langkah keselamatan sebelum memulakan kerja",
    },
    "Pekerja Asas": {
        "work": "melaksanakan tugas asas sokongan seperti pembersihan, pengangkutan dan bantuan di tempat kerja",
        "skills": [
            "kerja am",
            "kekuatan fizikal",
            "keselamatan asas",
            "kerja berpasukan",
        ],
        "goal": "mendapat pekerjaan yang lebih stabil dan meningkatkan kemahiran kerja",
        "style": "boleh diharap untuk tugas rutin dan membantu rakan kerja",
    },
    "Anggota Angkatan Tentera": {
        "work": "berkhidmat dalam perkhidmatan berseragam dengan latihan dan tugas operasi",
        "skills": [
            "disiplin",
            "kecergasan fizikal",
            "kerja berpasukan",
            "tindak balas pantas",
        ],
        "goal": "mengekalkan kesiapsiagaan dan menyumbang kepada keselamatan komuniti",
        "style": "berdisiplin dan mengutamakan arahan serta keselamatan",
    },
}

NON_WORK_OCCUPATION = "Pesara/Suri Rumah/Tiada pekerjaan/Pelajar"

EDUCATION_LEVELS = [
    "Tiada Pendidikan Formal",
    "Sekolah Rendah",
    "Menengah Rendah",
    "Menengah Atas",
    "Pra Universiti",
    "Program Sijil Kemahiran Khusus dan Teknikal",
    "Tertiari (Sijil/Diploma)",
    "Tertiari (Ijazah/Diploma Lanjutan dan Ke Atas)",
]

# Heuristic cohort profiles. They are assumptions, not official tables.
EDUCATION_PROFILES = {
    "20-39": [0.010, 0.050, 0.100, 0.340, 0.070, 0.070, 0.180, 0.180],
    "40-59": [0.020, 0.100, 0.150, 0.360, 0.040, 0.060, 0.150, 0.120],
    "60+": [0.040, 0.180, 0.200, 0.340, 0.030, 0.050, 0.100, 0.060],
}
EDUCATION_60_PLUS = [0.100, 0.300, 0.200, 0.250, 0.020, 0.040, 0.060, 0.030]
# The 60+ cohort includes people who left school earliest; age is split finer.
EDUCATION_PROFILES["60-74"] = EDUCATION_60_PLUS
EDUCATION_PROFILES["75+"] = [0.220, 0.380, 0.180, 0.160, 0.010, 0.020, 0.020, 0.010]

MARITAL_LABELS = [
    "Belum pernah berkahwin",
    "Berkahwin",
    "Bercerai",
    "Balu/Duda",
]
MARITAL_BY_AGE = {
    "20-24": [0.88, 0.10, 0.01, 0.01],
    "25-29": [0.45, 0.50, 0.035, 0.015],
    "30-34": [0.20, 0.72, 0.055, 0.025],
    "35-39": [0.11, 0.78, 0.065, 0.045],
    "40-44": [0.08, 0.79, 0.070, 0.060],
    "45-49": [0.07, 0.77, 0.080, 0.080],
    "50-54": [0.06, 0.75, 0.075, 0.115],
    "55-59": [0.06, 0.71, 0.070, 0.160],
    "60-64": [0.05, 0.67, 0.055, 0.225],
    "65-69": [0.05, 0.61, 0.045, 0.295],
    "70-74": [0.05, 0.52, 0.035, 0.395],
    "75-79": [0.05, 0.43, 0.025, 0.495],
    "80-84": [0.04, 0.32, 0.020, 0.620],
    "85+": [0.04, 0.22, 0.015, 0.725],
}

DIALECT_LEVELS = ["utama", "kerap", "sederhana", "terhad", "tiada"]

# Usage priors by ethnicity and broad age group. These are synthetic modelling
# assumptions and do not assert that ethnicity determines language ability.
USAGE_WEIGHTS = {
    "bumi_malay": {
        "young": [0.22, 0.35, 0.27, 0.13, 0.03],
        "middle": [0.34, 0.36, 0.20, 0.08, 0.02],
        "older": [0.46, 0.33, 0.14, 0.05, 0.02],
    },
    "bumi_other": {"all": [0.08, 0.18, 0.27, 0.28, 0.19]},
    "chinese": {"all": [0.04, 0.12, 0.26, 0.33, 0.25]},
    "indian": {"all": [0.06, 0.15, 0.27, 0.30, 0.22]},
    "other_citizen": {"all": [0.05, 0.14, 0.26, 0.30, 0.25]},
    "other_noncitizen": {"all": [0.02, 0.08, 0.20, 0.30, 0.40]},
}

SPORTS_BY_AGE = {
    "young": [
        "bermain badminton di gelanggang komuniti",
        "bermain futsal pada hujung minggu",
        "berjoging di taman atau sekitar kawasan perumahan",
        "berbasikal jarak dekat",
        "mendaki bukit pada cuti hujung minggu",
        "bermain bola sepak bersama rakan sekampung",
        "bersenam di rumah menggunakan video dalam talian",
    ],
    "middle": [
        "bermain badminton secara santai",
        "berjoging atau berjalan pantas pada waktu pagi",
        "berbasikal dan bersenam ringan",
        "memancing di sungai atau kolam berhampiran",
        "mendaki atau berjalan di kawasan tanah tinggi",
        "bersenam bersama komuniti setempat",
    ],
    "older": [
        "berjalan kaki pada waktu pagi",
        "berkebun atau menjaga tanaman di halaman",
        "bersenam ringan bersama komuniti warga emas",
        "memancing sebagai aktiviti riadah",
        "mengikuti senaman regangan di rumah",
        "berjalan-jalan di taman atau pasar pagi",
    ],
}

ARTS_POOL = [
    "menonton dan mengedit video pendek menggunakan telefon",
    "mengikuti persembahan muzik tempatan",
    "menyanyi secara santai ketika majlis keluarga",
    "mengambil gambar pemandangan dan kehidupan harian",
    "mencuba aktiviti kraf tangan dan hiasan rumah",
    "membaca cerpen dan novel dalam talian",
    "menghadiri program seni atau pameran komuniti",
    "melukis dan mewarna bersama ahli keluarga",
]

TRAVEL_POOL = [
    "suka berkunjung ke kawasan pesisiran pantai dalam Pahang",
    "biasa pulang ke kampung dan melawat saudara-mara",
    "gemar ke kawasan tanah tinggi untuk beriadah dan berehat",
    "pernah mengunjungi taman negara dan kawasan air terjun",
    "suka bersiar-siar di pasar malam dan bandar berdekatan",
    "merancang perjalanan ke Kuala Lumpur atau negeri jiran",
    "menyukai perjalanan pendek bersama keluarga pada hujung minggu",
]

CULINARY_POOL = [
    "menyukai masakan kampung dan lauk berasaskan ikan air tawar",
    "biasa memasak hidangan ringkas untuk keluarga",
    "menikmati makanan tempatan di warung dan pasar malam",
    "gemar mencuba resipi baharu daripada media sosial",
    "menggemari ulam, sambal dan sayur segar",
    "menikmati ikan patin dan hidangan berasaskan buah tempatan",
    "suka membeli hasil tani segar dan memasaknya pada hujung minggu",
]

GENERIC_SKILLS = [
    "komunikasi Bahasa Melayu",
    "penggunaan telefon pintar",
    "pengurusan masa",
    "kerjasama pasukan",
    "penyesuaian dengan suasana tempatan",
]

GENERIC_HOBBIES = [
    "berkumpul bersama keluarga",
    "menonton video dalam talian",
    "bersiar-siar di pasar malam",
    "membaca berita dan kandungan media sosial",
    "menyertai aktiviti gotong-royong komuniti",
]


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _weighted_choice(
    rng: random.Random, weights: dict[str, float] | list[float]
) -> int:
    """Return selected index from weights."""
    if isinstance(weights, dict):
        items = list(weights.items())
        total = sum(float(w) for _, w in items)
        draw = rng.random() * total
        acc = 0.0
        for idx, (_, weight) in enumerate(items):
            acc += float(weight)
            if draw <= acc:
                return idx
        return len(items) - 1
    total = sum(weights)
    draw = rng.random() * total
    acc = 0.0
    for idx, weight in enumerate(weights):
        acc += weight
        if draw <= acc:
            return idx
    return len(weights) - 1


def _normalise(weights: Iterable[float]) -> list[float]:
    vals = [max(0.0, float(v)) for v in weights]
    total = sum(vals)
    if total <= 0:
        return [1.0 / len(vals)] * len(vals)
    return [v / total for v in vals]


def load_population_cells(raw_dir: Path) -> list[dict[str, Any]]:
    path = raw_dir / "dosm" / "population_district.csv"
    cells: list[dict[str, Any]] = []
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if (
                row["state"] != "Pahang"
                or row["date"] != f"{REFERENCE_YEAR}-01-01"
                or row["sex"] not in ("male", "female")
                or row["age"] not in ADULT_AGE_BANDS
                or row["ethnicity"] not in ETHNICITY_LABELS
            ):
                continue
            population = float(row["population"] or 0)
            if population <= 0:
                continue
            cells.append(
                {
                    "district": row["district"],
                    "sex": row["sex"],
                    "age_band": row["age"],
                    "ethnicity": row["ethnicity"],
                    "population_thousands": population,
                }
            )
    if not cells:
        raise ValueError(f"no population cells found in {path}")
    return sorted(
        cells,
        key=lambda c: (c["district"], c["sex"], c["age_band"], c["ethnicity"]),
    )


def allocate_counts(cells: list[dict[str, Any]], n: int) -> list[int]:
    """Largest-remainder allocation of n personas across population cells."""
    total = sum(c["population_thousands"] for c in cells)
    quotas = [n * c["population_thousands"] / total for c in cells]
    counts = [math.floor(q) for q in quotas]
    remaining = n - sum(counts)
    order = sorted(
        range(len(cells)),
        key=lambda i: (
            -(quotas[i] - counts[i]),
            cells[i]["district"],
            cells[i]["sex"],
            cells[i]["age_band"],
            cells[i]["ethnicity"],
        ),
    )
    for i in order[:remaining]:
        counts[i] += 1
    return counts


def load_postcodes(raw_dir: Path) -> dict[str, list[str]]:
    path = raw_dir / "dosm" / "postcodes.csv"
    mapping: dict[str, list[str]] = {}
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["state"] != "Pahang":
                continue
            mapping.setdefault(row["city"], []).append(row["postcode"])
    return {city: sorted(set(codes)) for city, codes in sorted(mapping.items())}


def load_income(raw_dir: Path) -> dict[str, float]:
    path = raw_dir / "dosm" / "hh_income_district.csv"
    values: dict[str, float] = {}
    latest = None
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["state"] != "Pahang":
                continue
            if latest is None or row["date"] > latest:
                latest = row["date"]
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["state"] == "Pahang" and row["date"] == latest:
                values[row["district"]] = float(row["income_median"])
    return values


def load_sector_shares(raw_dir: Path) -> dict[str, dict[str, float]]:
    path = raw_dir / "dosm" / "gdp_district_real_supply.csv"
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    latest = max(r["date"] for r in rows)
    shares: dict[str, dict[str, float]] = {}
    for district in sorted({r["district"] for r in rows if r["state"] == "Pahang"}):
        raw = {
            r["sector"]: float(r["value"])
            for r in rows
            if r["state"] == "Pahang"
            and r["district"] == district
            and r["date"] == latest
            and r["series"] == "abs"
            and r["value"]
        }
        ag = raw.get("p1", 0.0)
        industry = raw.get("p2", 0.0) + raw.get("p3", 0.0) + raw.get("p4", 0.0)
        services = raw.get("p5", 0.0)
        total = ag + industry + services
        if total <= 0:
            shares[district] = {"agriculture": 0.25, "industry": 0.15, "services": 0.60}
        else:
            shares[district] = {
                "agriculture": ag / total,
                "industry": industry / total,
                "services": services / total,
            }
    return shares


def load_work_rates(
    raw_dir: Path, state_sex_path_raw: Path | None = None
) -> tuple[dict[str, dict[str, float]], dict[str, float]]:
    path = raw_dir / "dosm" / "lfs_district.csv"
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    latest = max(r["date"] for r in rows)
    district_rates: dict[str, dict[str, float]] = {}
    for row in rows:
        if row["state"] == "Pahang" and row["date"] == latest:
            district_rates[row["district"]] = {
                "lf_rate": float(row["p_rate"]) / 100.0,
                "unemployment_rate": float(row["u_rate"]) / 100.0,
            }
    sex_factors = {"male": 1.0, "female": 1.0}
    state_path = raw_dir / "dosm" / "lfs_state_sex.csv"
    if state_path.exists():
        with state_path.open(newline="", encoding="utf-8") as handle:
            state_rows = list(csv.DictReader(handle))
        state_latest = max(r["date"] for r in state_rows)
        by_sex = {
            r["sex"]: float(r["p_rate"])
            for r in state_rows
            if r["state"] == "Pahang" and r["date"] == state_latest
        }
        if "both" in by_sex and by_sex["both"] > 0:
            for sex in ("male", "female"):
                if sex in by_sex:
                    sex_factors[sex] = by_sex[sex] / by_sex["both"]
    return district_rates, sex_factors


def load_dialect_terms(raw_dir: Path) -> list[dict[str, Any]]:
    path = raw_dir / "pahang-dialect" / "pahang_seed.jsonl"
    terms = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("orthography") != "rumi":
            continue
        if row.get("kind") not in {
            "lexicon",
            "pronoun",
            "intensifier",
            "particle",
            "phrase",
        }:
            continue
        terms.append(row)
    if not terms:
        raise ValueError(f"no usable Rumi dialect terms found in {path}")
    return sorted(terms, key=lambda r: r["id"])


def _is_main_city(district: str, city: str) -> bool:
    weights = DISTRICT_CITIES[district]
    top = max(weights.items(), key=lambda kv: kv[1])[0]
    return city == top


def _postcode_for_city(
    rng: random.Random, city_postcodes: dict[str, list[str]], city: str
) -> str:
    codes = city_postcodes.get(city)
    if not codes:
        raise KeyError(f"no postcode for Pahang city {city!r}")
    return rng.choice(codes)


def _age_from_band(rng: random.Random, band: str) -> int:
    if band == "85+":
        return rng.randint(85, 95)
    low, high = band.split("-")
    return rng.randint(int(low), int(high))


def _education(
    age: int,
    rng: random.Random,
    district: str,
    income: dict[str, float],
    median_income: float,
    main_city: bool,
) -> str:
    if age < 40:
        base = EDUCATION_PROFILES["20-39"]
    elif age < 60:
        base = EDUCATION_PROFILES["40-59"]
    elif age < 75:
        base = EDUCATION_PROFILES["60-74"]
    else:
        base = EDUCATION_PROFILES["75+"]
    weights = list(base)
    inc_ratio = (
        income.get(district, median_income) / median_income if median_income else 1.0
    )
    tertiary_factor = _clamp(inc_ratio**0.7, 0.55, 1.55)
    tertiary_factor *= 1.05 if main_city else 0.88
    weights[6] *= tertiary_factor
    weights[7] *= tertiary_factor
    # Lower-income and non-main-town settings have slightly more adults whose
    # highest level is primary/lower secondary; renormalise after shifting a
    # small share from upper secondary.
    if tertiary_factor < 0.9:
        shift = min(0.06, 0.06 * (0.9 - tertiary_factor) / 0.35)
        weights[2] += shift
        weights[3] = max(0.01, weights[3] - shift)
    return EDUCATION_LEVELS[_weighted_choice(rng, _normalise(weights))]


def _marital(age: int, sex: str, rng: random.Random) -> str:
    band = next(b for b in MARITAL_BY_AGE if _in_age_band(age, b))
    weights = list(MARITAL_BY_AGE[band])
    if sex == "female":
        weights[3] *= 1.25
    else:
        weights[3] *= 0.80
    return MARITAL_LABELS[_weighted_choice(rng, _normalise(weights))]


def _in_age_band(age: int, band: str) -> bool:
    if band == "85+":
        return age >= 85
    low, high = band.split("-")
    return int(low) <= age <= int(high)


def _dialect_usage(
    age: int, ethnicity: str, main_city: bool, rng: random.Random
) -> str:
    table = USAGE_WEIGHTS[ethnicity]
    if "all" in table:
        base = list(table["all"])
        if age >= 50:
            # Older residents in a dialect area tend to have slightly more
            # exposure to local speech than younger adults.
            base[3] += 0.03
            base[4] = max(0.0, base[4] - 0.03)
    else:
        group = "young" if age < 40 else ("middle" if age < 60 else "older")
        base = list(table[group])
    if main_city and ethnicity == "bumi_malay":
        base[0] = max(0.0, base[0] - 0.05)
        base[2] += 0.05
    elif not main_city and ethnicity == "bumi_malay":
        base[0] += 0.03
        base[2] = max(0.0, base[2] - 0.03)
    elif main_city and ethnicity != "bumi_malay":
        base[2] = min(1.0, base[2] + 0.02)
        base[4] = max(0.0, base[4] - 0.02)
    return DIALECT_LEVELS[_weighted_choice(rng, _normalise(base))]


def _dialect_domains(level: str, rng: random.Random) -> list[str]:
    domains = [
        "keluarga",
        "rakan sebaya",
        "jiran",
        "pasar",
        "kedai kopi",
        "media sosial",
    ]
    if level == "utama":
        return domains
    if level == "kerap":
        return sorted(rng.sample(domains, 4))
    if level == "sederhana":
        return sorted(
            rng.sample(["keluarga", "rakan sebaya", "jiran", "pasar", "kedai kopi"], 2)
        )
    if level == "terhad":
        return sorted(
            rng.sample(["pasar", "kedai kopi", "rakan sebaya", "media sosial"], 1)
        )
    return []


def _dialect_profile(level: str, domains: list[str]) -> str:
    domain_text = ", ".join(domains)
    if level == "utama":
        return (
            "Pahang Malay ialah varieti utama dalam perbualan tidak formal, "
            f"terutamanya dalam domain {domain_text}. Bertukar kepada Bahasa Melayu "
            "standard dalam urusan rasmi, pendidikan dan penulisan."
        )
    if level == "kerap":
        return (
            f"Kerap menggunakan Pahang Malay dalam domain {domain_text}, dengan "
            "peralihan kepada Bahasa Melayu standard mengikut situasi dan lawan bicara."
        )
    if level == "sederhana":
        return (
            f"Memahami dan menggunakan Pahang Malay secara sederhana dalam domain "
            f"{domain_text}; lebih kerap menggunakan Bahasa Melayu standard atau bahasa "
            "lain dalam urusan harian."
        )
    if level == "terhad":
        return (
            "Mengenali sebilangan kecil perkataan dan frasa Pahang Malay, terutamanya "
            f"dalam domain {domain_text}; komunikasi harian lebih banyak dalam Bahasa "
            "Melayu standard atau bahasa lain."
        )
    return (
        "Tidak menggunakan Pahang Malay sebagai bahasa perbualan; komunikasi harian "
        "dalam Bahasa Melayu standard atau bahasa lain. Pendedahan kepada dialek "
        "tempatan terhad kepada perkataan yang didengar di sekeliling komuniti."
    )


def _labour_status(
    age: int,
    sex: str,
    district: str,
    rng: random.Random,
    rates: dict[str, dict[str, float]],
    sex_factors: dict[str, float],
) -> str:
    rate = rates.get(district, {"lf_rate": 0.654, "unemployment_rate": 0.018})
    in_lf = _clamp(rate["lf_rate"] * sex_factors.get(sex, 1.0), 0.10, 0.95)
    if age >= 65:
        in_lf = 0.10
    unemployment = in_lf * rate["unemployment_rate"]
    employed = max(0.0, in_lf - unemployment)
    outside = max(0.0, 1.0 - in_lf)
    labels = ["Bekerja", "Penganggur", "Luar Tenaga Buruh"]
    return labels[_weighted_choice(rng, _normalise([employed, unemployment, outside]))]


def _occupation(
    age: int,
    sex: str,
    labour_status: str,
    education: str,
    district: str,
    sector_shares: dict[str, dict[str, float]],
    rng: random.Random,
) -> str:
    if labour_status != "Bekerja":
        return NON_WORK_OCCUPATION
    labels = list(OCCUPATION_INFO.keys())
    if (
        education == "Tertiary (Ijazah/Diploma Lanjutan dan Ke Atas)"
        or education == "Tertiary (Sijil/Diploma)"
    ):
        weights = [7, 26, 20, 10, 17, 4, 5, 4, 3, 1]
    elif education in (
        "Pra Universiti",
        "Program Sijil Kemahiran Khusus dan Teknikal",
        "Menengah Atas",
    ):
        weights = [4, 10, 17, 12, 24, 9, 11, 7, 5, 1]
    else:
        weights = [2, 4, 6, 5, 24, 20, 16, 13, 9, 1]
    # Ensure labels align with the documented 10 MASCO major groups.
    weights = _normalise(weights)
    shares = sector_shares.get(
        district, {"agriculture": 0.25, "industry": 0.15, "services": 0.60}
    )
    ag_factor = _clamp((shares["agriculture"] / 0.25) ** 0.7, 0.25, 2.5)
    ind_factor = _clamp((shares["industry"] / 0.15) ** 0.7, 0.30, 2.5)
    svc_factor = _clamp((shares["services"] / 0.60) ** 0.5, 0.60, 1.50)
    # indexes: 0 Pengurus, 1 Profesional, 2 Juruteknik, 3 Perkeranian,
    # 4 Perkhidmatan/jualan, 5 Pertanian, 6 Pertukangan, 7 Mesin,
    # 8 Asas, 9 Tentera
    weights[5] *= ag_factor
    weights[8] *= 0.5 + 0.5 * ag_factor
    weights[6] *= ind_factor
    weights[7] *= ind_factor
    for idx in (0, 1, 2, 3, 4):
        weights[idx] *= svc_factor
    if sex == "female":
        for idx in (5, 6, 7):
            weights[idx] *= 0.72
        for idx in (3, 4):
            weights[idx] *= 1.22
        for idx in (0, 1, 2):
            weights[idx] *= 1.08
    else:
        for idx in (5, 6, 7):
            weights[idx] *= 1.10
        for idx in (3, 4):
            weights[idx] *= 0.90
    weights[9] *= 1.5 if sex == "male" else 0.4
    return labels[_weighted_choice(rng, weights)]


def _pick_narrative_items(rng: random.Random, pool: list[str], count: int) -> list[str]:
    return rng.sample(pool, min(count, len(pool)))


def _professional_persona(
    age: int,
    sex: str,
    labour_status: str,
    occupation: str,
    education: str,
    rng: random.Random,
) -> str:
    if labour_status == "Penganggur":
        return (
            "Buat masa ini sedang mencari pekerjaan dan menjalani rutin harian yang "
            "berfokus kepada permohonan kerja, latihan kemahiran atau bantuan keluarga."
        )
    if labour_status == "Luar Tenaga Buruh":
        if age >= 60:
            return (
                "Sudah tidak aktif dalam pasaran kerja dan memberi tumpuan kepada "
                "keluarga, kesihatan serta aktiviti komuniti."
            )
        if age <= 24:
            return (
                "Buat masa ini di luar tenaga buruh, dengan sebahagian masa digunakan "
                "untuk pembelajaran, latihan kemahiran atau urusan keluarga."
            )
        return (
            "Buat masa ini di luar tenaga buruh dan mengurus urusan rumah, keluarga "
            "atau aktiviti komuniti secara tidak formal."
        )
    info = OCCUPATION_INFO[occupation]
    return (
        f"Bekerja sebagai {occupation.lower()} dan {info['work']}. "
        f"Ciri kerja: {info['style']}."
    )


def _persona(
    age: int,
    marital: str,
    city: str,
    district: str,
    occupation: str,
    labour_status: str,
    usage: str,
) -> str:
    marital_text = {
        "Belum pernah berkahwin": "belum pernah berkahwin",
        "Berkahwin": "berkahwin",
        "Bercerai": "bercerai",
        "Balu/Duda": "balu atau duda",
    }[marital]
    if labour_status == "Bekerja":
        work_text = f"bekerja dalam kategori {occupation}"
    elif labour_status == "Penganggur":
        work_text = "sedang mencari pekerjaan"
    else:
        work_text = "di luar tenaga buruh"
    dialect_text = {
        "utama": "Pahang Malay menjadi varieti utama dalam perbualan tidak formal",
        "kerap": "kerap menggunakan Pahang Malay dalam perbualan tidak formal",
        "sederhana": "menggunakan Pahang Malay secara sederhana",
        "terhad": "mengenali sebilangan kecil ungkapan Pahang Malay",
        "tiada": "tidak menggunakan Pahang Malay sebagai bahasa perbualan",
    }[usage]
    context = DISTRICT_CONTEXT.get(district, "berada di Pahang")
    place = city if city == district else f"{city}, {district}"
    return (
        f"Seorang penduduk berumur {age} tahun yang {marital_text}, tinggal di {place}. "
        f"Kawasan ini {context}. {work_text.capitalize()}; {dialect_text}."
    )


def _sports_persona(age: int, rng: random.Random) -> str:
    group = "young" if age < 40 else ("middle" if age < 60 else "older")
    activity = rng.choice(SPORTS_BY_AGE[group])
    frequency = rng.choice(
        ["sekali seminggu", "dua hingga tiga kali seminggu", "secara tidak tetap"]
    )
    return (
        f"Biasa {activity} {frequency}. Lebih suka senaman yang mudah disesuaikan dengan "
        "jadual kerja dan ruang komuniti setempat."
    )


def _arts_persona(rng: random.Random) -> str:
    a, b = rng.sample(ARTS_POOL, 2)
    return (
        f"Suka {a} serta {b}. Menganggap aktiviti seni sebagai cara berehat dan "
        "mengekalkan hubungan dengan komuniti."
    )


def _travel_persona(district: str, rng: random.Random) -> str:
    a, b = rng.sample(TRAVEL_POOL, 2)
    context = DISTRICT_CONTEXT.get(district, "berada di Pahang")
    return (
        f"Dia {a} dan {b}. Kawasan ini {context}, jadi perjalanan pendek dalam "
        "negeri sering menjadi pilihan pada hujung minggu."
    )


def _culinary_persona(rng: random.Random) -> str:
    a, b = rng.sample(CULINARY_POOL, 2)
    skill = rng.choice(["asas", "sederhana", "mahir"])
    return f"Dia {a} dan {b}. Tahap kemahiran memasak: {skill}."


def _cultural_background(ethnicity: str, district: str, usage: str, age: int) -> str:
    if ethnicity == "bumi_malay":
        base = (
            f"Berlatarbelakangkan komuniti Melayu di {district}. Bahasa Melayu digunakan "
            "dalam urusan harian, dengan pendedahan kepada varieti tempatan Pahang."
        )
    elif ethnicity == "bumi_other":
        base = (
            f"Berlatarbelakangkan komuniti Bumiputera lain di {district}. Bahasa Melayu "
            "digunakan untuk urusan harian dan interaksi antara komuniti."
        )
    elif ethnicity == "chinese":
        base = (
            f"Berlatarbelakangkan komuniti Cina di {district}. Bahasa Melayu digunakan "
            "untuk urusan harian, dengan bahasa ibunda atau bahasa komuniti dalam keluarga."
        )
    elif ethnicity == "indian":
        base = (
            f"Berlatarbelakangkan komuniti India di {district}. Bahasa Melayu digunakan "
            "untuk urusan harian, dengan bahasa ibunda atau bahasa komuniti dalam keluarga."
        )
    elif ethnicity == "other_citizen":
        base = (
            f"Warganegara Malaysia daripada kategori etnik lain yang menetap di {district}. "
            "Bahasa Melayu digunakan untuk urusan harian dan interaksi dengan komuniti setempat."
        )
    else:
        base = (
            f"Bukan warganegara yang menetap di {district}. Bahasa Melayu standard atau "
            "bahasa lain digunakan untuk urusan harian, dengan pendedahan terhad kepada "
            "dialek tempatan."
        )
    if age >= 50:
        base += (
            " Sudah lama menetap di kawasan ini dan mengenali norma komuniti setempat."
        )
    else:
        base += " Mengenali norma komuniti setempat melalui keluarga, sekolah atau tempat kerja."
    base += f" Tahap penggunaan Pahang Malay dalam profil ini: {usage}."
    return base


def _skills_and_expertise(
    occupation: str, education: str, labour_status: str, rng: random.Random
) -> tuple[str, list[str]]:
    if labour_status == "Bekerja":
        info = OCCUPATION_INFO[occupation]
        skills = list(info["skills"])
    else:
        skills = []
    if not any("Bahasa Melayu" in item for item in skills):
        skills.append("komunikasi Bahasa Melayu")
    for generic in rng.sample(GENERIC_SKILLS, 3):
        if generic not in skills and len(skills) < 6:
            skills.append(generic)
    skills = skills[:6]
    narrative = (
        "Kemahiran utama termasuk "
        + ", ".join(skills[:-1])
        + f" serta {skills[-1]}. Latar pendidikan tertinggi: {education}."
    )
    return narrative, skills


def _hobbies_and_interests(age: int, rng: random.Random) -> tuple[str, list[str]]:
    sports_group = "young" if age < 40 else ("middle" if age < 60 else "older")
    hobby_a = rng.choice(SPORTS_BY_AGE[sports_group])
    hobby_b = rng.choice(ARTS_POOL)
    hobby_c = rng.choice(GENERIC_HOBBIES)
    items = [hobby_a, "aktiviti seni dan video", hobby_c]
    # Keep the JSON list short and readable while the narrative names the
    # concrete activity.
    narrative = f"Antara minat termasuk {hobby_a}, {hobby_b} dan {hobby_c}."
    return narrative, items


def _career_goals(
    age: int, labour_status: str, occupation: str, education: str, rng: random.Random
) -> str:
    if labour_status == "Penganggur":
        return (
            "Sasaran utama ialah mendapatkan pekerjaan yang stabil, meningkatkan "
            "kemahiran yang boleh dipasarkan dan mengurangkan tekanan kewangan keluarga."
        )
    if labour_status == "Luar Tenaga Buruh":
        if age >= 60:
            return (
                "Menyasarkan kehidupan persaraan yang sihat, hubungan keluarga yang "
                "erat dan penglibatan sederhana dalam aktiviti komuniti."
            )
        if age <= 24:
            return (
                "Menyasarkan penyiapan pengajian atau latihan kemahiran, diikuti "
                "dengan langkah awal memasuki pasaran kerja."
            )
        return (
            "Menyasarkan kestabilan rumahtangga, pengurusan kewangan yang berhemah "
            "dan peluang latihan kemahiran secara berkala."
        )
    info = OCCUPATION_INFO[occupation]
    return (
        f"Berhasrat untuk {info['goal']}. Dalam jangka panjang, mahu mengekalkan "
        "pekerjaan yang stabil dan menyokong keluarga serta komuniti tempatan."
    )


def _dialect_terms_for(
    terms: list[dict[str, Any]], level: str, rng: random.Random
) -> list[dict[str, Any]]:
    count = {"utama": 4, "kerap": 3, "sederhana": 2, "terhad": 1, "tiada": 0}[level]
    chosen = rng.sample(terms, count) if count else []
    result = []
    for row in sorted(chosen, key=lambda r: r["id"]):
        result.append(
            {
                "id": row["id"],
                "term": row["pahang"],
                "standard_malay": row["standard_malay"],
                "english": row["english"],
                "kind": row["kind"],
                "source_ids": row["source_ids"],
                "license": row["license"],
            }
        )
    return result


def generate_dataset(
    raw_dir: Path, n: int = N_DEFAULT, seed: int = SEED
) -> list[dict[str, Any]]:
    cells = load_population_cells(raw_dir)
    counts = allocate_counts(cells, n)
    postcodes = load_postcodes(raw_dir)
    income = load_income(raw_dir)
    median_income = sorted(income.values())[len(income) // 2] if income else 5000.0
    sectors = load_sector_shares(raw_dir)
    rates, sex_factors = load_work_rates(raw_dir)
    terms = load_dialect_terms(raw_dir)

    # Validate district-city coverage before generating.
    for district, city_weights in DISTRICT_CITIES.items():
        for city in city_weights:
            if city not in postcodes:
                raise KeyError(f"city {city!r} absent from postcode dictionary")

    rng = random.Random(seed)
    records: list[dict[str, Any]] = []
    idx = 0
    for cell, count in zip(cells, counts):
        if count <= 0:
            continue
        district = cell["district"]
        sex_code = cell["sex"]
        age_band = cell["age_band"]
        ethnicity = cell["ethnicity"]
        city_weights = DISTRICT_CITIES[district]
        for _ in range(count):
            idx += 1
            age = _age_from_band(rng, age_band)
            city = rng.choices(
                list(city_weights.keys()),
                weights=list(city_weights.values()),
                k=1,
            )[0]
            main_city = _is_main_city(district, city)
            postcode = _postcode_for_city(rng, postcodes, city)
            education = _education(age, rng, district, income, median_income, main_city)
            marital = _marital(age, sex_code, rng)
            labour = _labour_status(age, sex_code, district, rng, rates, sex_factors)
            occupation = _occupation(
                age, sex_code, labour, education, district, sectors, rng
            )
            usage = _dialect_usage(age, ethnicity, main_city, rng)
            domains = _dialect_domains(usage, rng)
            dialect_terms = _dialect_terms_for(terms, usage, rng)
            skills_narrative, skills_list = _skills_and_expertise(
                occupation, education, labour, rng
            )
            hobbies_narrative, hobbies_list = _hobbies_and_interests(age, rng)
            record = {
                "uuid": str(uuid.uuid5(NAMESPACE, f"{seed}:{idx}")),
                "professional_persona": _professional_persona(
                    age, sex_code, labour, occupation, education, rng
                ),
                "sports_persona": _sports_persona(age, rng),
                "arts_persona": _arts_persona(rng),
                "travel_persona": _travel_persona(district, rng),
                "culinary_persona": _culinary_persona(rng),
                "persona": _persona(
                    age, marital, city, district, occupation, labour, usage
                ),
                "cultural_background": _cultural_background(
                    ethnicity, district, usage, age
                ),
                "skills_and_expertise": skills_narrative,
                "skills_and_expertise_list": json.dumps(
                    skills_list, ensure_ascii=False
                ),
                "hobbies_and_interests": hobbies_narrative,
                "hobbies_and_interests_list": json.dumps(
                    hobbies_list, ensure_ascii=False
                ),
                "career_goals_and_ambitions": _career_goals(
                    age, labour, occupation, education, rng
                ),
                "sex": SEX_LABELS[sex_code],
                "age": age,
                "marital_status": marital,
                "education_level": education,
                "occupation": occupation,
                "labour_status": labour,
                "region": "Wilayah Pantai Timur",
                "state": "Pahang",
                "district": district,
                "city": city,
                "postcode": postcode,
                "country": "Malaysia",
                # Pahang dialect-aware extensions
                "ethnicity_code": ethnicity,
                "citizenship_status": (
                    "Bukan warganegara"
                    if ethnicity == "other_noncitizen"
                    else "Warganegara"
                ),
                "dialect_usage_level": usage,
                "dialect_domains": json.dumps(domains, ensure_ascii=False),
                "dialect_profile": _dialect_profile(usage, domains),
                "pahang_dialect_terms": json.dumps(dialect_terms, ensure_ascii=False),
                "dialect_terms_source": f"pahang-dialect@v{DIALECT_VERSION}",
                "synthetic": True,
                "generation_method": GENERATION_METHOD,
                "dosm_reference_year": REFERENCE_YEAR,
            }
            records.append(record)
    return records


def dataset_sha256(records: list[dict[str, Any]]) -> str:
    payload = "\n".join(
        json.dumps(r, ensure_ascii=False, sort_keys=True) for r in records
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def write_jsonl(records: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def write_csv(records: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not records:
        return
    fieldnames = list(records[0].keys())
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)


def summarise(records: list[dict[str, Any]]) -> dict[str, Any]:
    def counts(key: str) -> dict[str, int]:
        return dict(sorted(Counter(r[key] for r in records).items()))

    terms = Counter()
    for record in records:
        for term in json.loads(record["pahang_dialect_terms"]):
            terms[term["id"]] += 1
    return {
        "rows": len(records),
        "unique_uuids": len({r["uuid"] for r in records}),
        "district": counts("district"),
        "sex": counts("sex"),
        "ethnicity_code": counts("ethnicity_code"),
        "dialect_usage_level": counts("dialect_usage_level"),
        "occupation": counts("occupation"),
        "labour_status": counts("labour_status"),
        "education_level": counts("education_level"),
        "distinct_dialect_terms_used": len(terms),
        "dialect_term_rows": sum(terms.values()),
    }
