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

**Persona sintetik yang sedar dialek untuk Pahang, Malaysia.** Himpunan data kecil dan boleh dijana semula (*reproducible*) yang berlandaskan statistik rasmi DOSM dan istilah Melayu Pahang yang ada sumber.

Halaman ni kami sediakan untuk anak-anak Pahang, penyelidik, pembina model bahasa dan sesiapa yang nak kenal **Loghat Pahang** melalui data terbuka. Kalau aok nak bina sistem yang faham konteks tempatan, dataset ni boleh jadi titik mula — dengan syarat baca had dan peringatan di bawah.

- **3,000** baris persona sintetik
- **35 lajur** — enam naratif persona, demografi, geografi, kemahiran, matlamat dan profil dialek Pahang
- **11 daerah** di Pahang, julat umur dewasa (20–24 hingga 85+), enam kategori etnik DOSM
- **0–4 istilah Melayu Pahang** setiap baris yang ada sumber, daripada [`pahang-dialect` v0.2.0](https://github.com/Adeeb5/pahang-dialect/releases/tag/v0.2.0)
- Setiap baris ada `synthetic: true` dan `generation_method: "rule-based-template-v1"`

> **Penting:** dataset ni **sintetik dan dijana melalui templat**. Ia bukan tentang orang sebenar, **belum disemak oleh penutur asli**, dan **bukan** korpus yang dijana oleh LLM. Baca [Had dan peringatan](#had-dan-peringatan) sebelum guna.

## Fail

| Fail | Keterangan |
|---|---|
| `pahang_personas.jsonl` | Dataset utama, 3,000 baris, JSON Lines UTF-8 |
| `pahang_personas.csv` | Baris yang sama dalam CSV (lajur senarai disimpan sebagai rentetan JSON) |
| `pahang_personas_sample.jsonl` | 12 baris pertama |
| `schema.json` | Definisi medan, enum dan nota asas |
| `sources.json` | URL sumber, semakan, lesen dan hash SHA-256 |
| `assumptions.json` | Setiap heuristik dan pemberat bandar yang digunakan oleh penjana |
| `DATA_CARD.md` | Kad data penuh |
| `METHODOLOGY.md` | Algoritma penjanaan dan apa yang rasmi berbanding heuristik |
| `ATTRIBUTION.md` | Atribusi sumber dan pelesenan |
| `AI_DISCLOSURE.md` | Pendedahan bantuan AI |

## Cara guna

```python
from datasets import load_dataset
import json

ds = load_dataset("AdeebMY/pahang-personas", split="train")
row = ds[0]

print(row["persona"])
print(row["dialect_usage_level"])
print(json.loads(row["pahang_dialect_terms"])[:2])
```

Atau dengan pandas:

```python
import pandas as pd
df = pd.read_json("pahang_personas.jsonl", lines=True)
print(df.shape)  # (3000, 35)
```

Medan senarai seperti `pahang_dialect_terms`, `dialect_domains`, `skills_and_expertise` dan `hobbies_and_interests` disimpan sebagai rentetan JSON. Jadi, parse dengan `json.loads` atau baca terus dengan `pd.read_json`.

## Apa yang ada dalam satu baris?

**Naratif persona:** `professional_persona`, `sports_persona`, `arts_persona`, `travel_persona`, `culinary_persona`, `persona`, `cultural_background`, `skills_and_expertise`, `hobbies_and_interests`, `career_goals_and_ambitions`.

**Demografi dan geografi:** `sex`, `age`, `marital_status`, `education_level`, `occupation`, `labour_status`, `ethnicity_code`, `citizenship_status`, `region`, `state`, `district`, `city`, `postcode`, `country`.

**Lapisan dialek:** `dialect_usage_level` (`utama`, `kerap`, `sederhana`, `terhad`, `tiada`), `dialect_domains`, `dialect_profile`, `pahang_dialect_terms`, `dialect_terms_source`.

**Asal-usul data:** `uuid`, `synthetic`, `generation_method`, `dosm_reference_year`.

Tiada medan nama secara sengaja. Poskod mengenal pasti lokaliti Pahang daripada kamus poskod data.gov.my; ia **bukan** alamat rumah.

## Macam mana baris dijana

1. **Sel populasi:** bilangan dewasa mengikut daerah × jantina × kumpulan umur × etnik daripada DOSM `population_district.csv` (2025-01-01).
2. **Peruntukan largest-remainder:** 3,000 persona diagihkan secara berkadar merentas sel, jadi marginal rasmi dikekalkan setakat pembundaran.
3. **Lokaliti:** bandar disampel menggunakan pemberat yang ditetapkan; poskod diambil daripada senarai data.gov.my untuk bandar tersebut.
4. **Heuristik:** umur, status perkahwinan, pendidikan, status buruh dan pekerjaan menggunakan taburan yang didokumenkan, dikalibrasi dengan penunjuk tenaga kerja, pendapatan dan KDNK daerah.
5. **Lapisan dialek:** prior sintetik mengikut kod etnik dan kumpulan umur; etnik ialah **prior lemah sahaja** dan tidak menentukan keupayaan dialek. Tahap penggunaan menetapkan 4 / 3 / 2 / 1 / 0 istilah yang dipaparkan.
6. **Naratif:** templat Melayu tetap dan pilihan daripada pool. Tiada LLM dipanggil.

Hanya peruntukan sel populasi yang rasmi. Pemberat bandar, pendidikan, status perkahwinan, pekerjaan, kalibrasi buruh dan prior dialek ialah heuristik sintetik yang didokumenkan dalam `assumptions.json`.

## Had dan peringatan

- **Bukan orang sebenar.** Setiap baris adalah sintetik.
- **Belum disemak oleh penutur asli.** Naratif Melayu ialah templat dan perlu semakan komuniti.
- **Bukan dijana oleh LLM.** Naratif bersifat formulaik secara reka bentuk.
- **Etnik adalah agregat dan lemah.** Jangan guna untuk profil etnik atau keputusan berimpak tinggi.
- **Istilah dialek ialah contoh.** Lampiran adalah rawak mengikut tahap penggunaan dan tidak memodelkan perbendaharaan kata penutur sebenar.
- **Tiada medan agama, pendapatan, ketidakupayaan, migrasi atau isi rumah.**

## Lesen dan atribusi

- **Dataset gabungan:** CC-BY-SA-4.0.
- **Kod** (repositori GitHub): MIT.
- **Input DOSM / OpenDOSM dan data.gov.my:** CC BY 4.0.
- **Petikan istilah Melayu Pahang:** CC-BY-SA-4.0, daripada `pahang-dialect` v0.2.0, berasal daripada Wikipedia Inggeris "Pahang Malay" (rev `1391393208`), Wikipedia Melayu "Bahasa Melayu Pahang" (rev `6818820`) dan, di hulu, JATMA 2023 (CC BY 4.0; entri IPA tidak disertakan di sini).

Rujukan komuniti (diperiksa untuk pengesahan, tidak diedarkan semula kerana tiada lesen penggunaan semula yang jelas): [halaman Facebook I ♥ PAHANG](https://www.facebook.com/ILOVEPAHANG), fanpage komuniti Pahang untuk memartabatkan "Loghat Pahang". Ia dicatat sebagai `facebook-ilovepahang` dalam semakan sumber `pahang-dialect`.

Lihat `ATTRIBUTION.md` dan `sources.json` dalam repositori ini untuk URL tepat, semakan dan hash SHA-256.

## Pautan

- **GitHub:** https://github.com/Adeeb5/pahang-personas
- **Release:** https://github.com/Adeeb5/pahang-personas/releases/tag/v0.1.0
- **Dataset dialek:** https://github.com/Adeeb5/pahang-dialect

## Sitasi

> Adeeb (2026). *Pahang Personas: Dialect-Aware Synthetic Personas for Pahang, Malaysia* (v0.1.0) [Data set]. https://github.com/Adeeb5/pahang-personas

## Pendedahan AI

Kod dan dokumentasi ditulis dengan bantuan AI (Claude Code). Baris dataset dihasilkan oleh templat deterministik, bukan LLM.

## English quick summary

**Pahang Personas** is a synthetic, dialect-aware persona dataset for Pahang, Malaysia: 3,000 rows and 35 columns, grounded in DOSM 2025 population cells and source-linked Pahang Malay terms. The rows are template-generated, do not describe real people, and are not native-speaker validated. See `DATA_CARD.md`, `METHODOLOGY.md` and `ATTRIBUTION.md` for the full documentation.
