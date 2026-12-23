"""Command line interface for pahang-personas."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .dataset import load_jsonl, validate_records
from .generate import (
    N_DEFAULT,
    SEED,
    generate_dataset,
    summarise,
    write_csv,
    write_jsonl,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA = REPO_ROOT / "data" / "pahang_personas.jsonl"
DEFAULT_RAW = REPO_ROOT / "raw"
DEFAULT_SCHEMA = REPO_ROOT / "data" / "schema.json"


def _cmd_stats(args: argparse.Namespace) -> int:
    records = load_jsonl(Path(args.data))
    stats = summarise(records)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    records = load_jsonl(Path(args.data))
    schema = json.loads(Path(args.schema).read_text(encoding="utf-8"))
    errors = validate_records(records, Path(args.raw), schema)
    if errors:
        for error in errors[:50]:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"Validation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1
    print(f"OK: {len(records)} rows validated against {args.schema}")
    return 0


def _cmd_generate(args: argparse.Namespace) -> int:
    raw_dir = Path(args.raw)
    records = generate_dataset(raw_dir, n=args.n, seed=args.seed)
    out = Path(args.out)
    write_jsonl(records, out)
    if args.csv:
        write_csv(records, Path(args.csv))
    if args.sample:
        write_jsonl(records[: args.sample], Path(args.sample_out))
    print(f"Generated {len(records)} personas (n={args.n}, seed={args.seed}) -> {out}")
    return 0


def _cmd_show(args: argparse.Namespace) -> int:
    records = load_jsonl(Path(args.data))
    if args.index is not None:
        record = records[args.index]
    elif args.uuid:
        matches = [r for r in records if r["uuid"] == args.uuid]
        if not matches:
            print(f"UUID not found: {args.uuid}", file=sys.stderr)
            return 1
        record = matches[0]
    else:
        record = records[0]
    print(json.dumps(record, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pahang-personas",
        description="Inspect and validate the Pahang synthetic persona dataset.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    stats = sub.add_parser("stats", help="print summary counts")
    stats.add_argument("--data", default=str(DEFAULT_DATA))
    stats.set_defaults(func=_cmd_stats)

    validate = sub.add_parser("validate", help="validate dataset against schema")
    validate.add_argument("--data", default=str(DEFAULT_DATA))
    validate.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    validate.add_argument("--raw", default=str(DEFAULT_RAW))
    validate.set_defaults(func=_cmd_validate)

    generate = sub.add_parser("generate", help="regenerate the dataset from raw files")
    generate.add_argument("--raw", default=str(DEFAULT_RAW))
    generate.add_argument("--out", default=str(DEFAULT_DATA))
    generate.add_argument(
        "--csv", default=str(REPO_ROOT / "data" / "pahang_personas.csv")
    )
    generate.add_argument("--n", type=int, default=N_DEFAULT)
    generate.add_argument("--seed", type=int, default=SEED)
    generate.add_argument("--sample", type=int, default=12)
    generate.add_argument(
        "--sample-out",
        default=str(REPO_ROOT / "data" / "pahang_personas_sample.jsonl"),
    )
    generate.set_defaults(func=_cmd_generate)

    show = sub.add_parser("show", help="show one persona as JSON")
    show.add_argument("--data", default=str(DEFAULT_DATA))
    show.add_argument("--index", type=int, default=None)
    show.add_argument("--uuid", default=None)
    show.set_defaults(func=_cmd_show)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
