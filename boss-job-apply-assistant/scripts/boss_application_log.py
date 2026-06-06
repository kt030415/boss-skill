#!/usr/bin/env python3
"""Maintain a CSV log of Boss applications for restart-safe deduplication."""

from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_LOG = Path("boss-applications.csv")
FIELDNAMES = [
    "timestamp",
    "company",
    "role",
    "target_type",
    "location",
    "action",
    "notes",
    "dedupe_key",
]


def normalize_value(value: str) -> str:
    return " ".join(str(value or "").strip().split())


def build_dedupe_key(company: str, role: str) -> str:
    return f"{normalize_value(company).lower()}|{normalize_value(role).lower()}"


def load_records(path: Path | str):
    path = Path(path)
    if not path.exists():
        return []

    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        records = list(csv.DictReader(handle))

    for record in records:
        if not record.get("dedupe_key"):
            record["dedupe_key"] = build_dedupe_key(
                record.get("company", ""),
                record.get("role", ""),
            )
    return records


def check_application(path: Path | str, company: str, role: str):
    key = build_dedupe_key(company, role)
    for record in load_records(path):
        if record.get("dedupe_key") == key:
            return {
                "duplicate": True,
                "dedupe_key": key,
                "match": record,
                "log": str(Path(path)),
            }
    return {
        "duplicate": False,
        "dedupe_key": key,
        "match": None,
        "log": str(Path(path)),
    }


def record_application(
    path: Path | str,
    company: str,
    role: str,
    target_type: str = "",
    location: str = "",
    action: str = "apply",
    notes: str = "",
):
    path = Path(path)
    duplicate = check_application(path, company=company, role=role)
    if duplicate["duplicate"]:
        return {
            "recorded": False,
            "duplicate": True,
            "dedupe_key": duplicate["dedupe_key"],
            "match": duplicate["match"],
            "log": str(path),
        }

    path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not path.exists() or path.stat().st_size == 0
    row = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "company": normalize_value(company),
        "role": normalize_value(role),
        "target_type": normalize_value(target_type),
        "location": normalize_value(location),
        "action": normalize_value(action),
        "notes": normalize_value(notes),
        "dedupe_key": duplicate["dedupe_key"],
    }

    with path.open("a", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
        if write_header:
            writer.writeheader()
        writer.writerow(row)

    return {
        "recorded": True,
        "duplicate": False,
        "dedupe_key": row["dedupe_key"],
        "record": row,
        "log": str(path),
    }


def run_check(args):
    return check_application(args.log, company=args.company, role=args.role)


def run_add(args):
    return record_application(
        args.log,
        company=args.company,
        role=args.role,
        target_type=args.target_type,
        location=args.location,
        action=args.action,
        notes=args.notes,
    )


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    check = subparsers.add_parser("check", help="Check whether a company and role were already applied to.")
    check.add_argument("--log", type=Path, default=DEFAULT_LOG)
    check.add_argument("--company", required=True)
    check.add_argument("--role", required=True)
    check.set_defaults(func=run_check)

    add = subparsers.add_parser("add", help="Append a successful application unless it is already logged.")
    add.add_argument("--log", type=Path, default=DEFAULT_LOG)
    add.add_argument("--company", required=True)
    add.add_argument("--role", required=True)
    add.add_argument("--target-type", default="")
    add.add_argument("--location", default="")
    add.add_argument("--action", default="apply")
    add.add_argument("--notes", default="")
    add.set_defaults(func=run_add)

    return parser


def write_json(payload):
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    result = args.func(args)
    write_json({"ok": True, "result": result})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
