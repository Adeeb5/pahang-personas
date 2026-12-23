"""Pahang dialect-aware synthetic persona dataset (stdlib-only)."""

from .generate import (
    DATASET_VERSION,
    GENERATION_METHOD,
    N_DEFAULT,
    SEED,
    dataset_sha256,
    generate_dataset,
    summarise,
    write_csv,
    write_jsonl,
)

__version__ = "0.1.0"

__all__ = [
    "DATASET_VERSION",
    "GENERATION_METHOD",
    "N_DEFAULT",
    "SEED",
    "dataset_sha256",
    "generate_dataset",
    "summarise",
    "write_csv",
    "write_jsonl",
    "__version__",
]
