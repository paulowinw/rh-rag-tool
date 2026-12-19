#!/usr/bin/env python3
"""Manage hex-ID job opportunity CSV trackers in `2- Opportunities/`."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sys
from typing import Dict, Iterable, List, Set
from urllib.parse import parse_qs, urlparse

REQUIRED_COLUMNS = [
    "id",
    "position_name",
    "company_name",
    "link",
    "location",
    "match_score",
    "target_cv",
    "notes",
]
HEX_ID_PATTERN = re.compile(r"^[0-9a-f]{6}$")
GENERIC_CAREER_PATHS = {
    "/careers",
    "/career",
    "/jobs",
    "/job",
    "/vagas",
    "/vaga",
    "/carreiras",
    "/trabalhe-conosco",
    "/work-with-us",
    "/join-us",
    "/opportunities",
    "/open-positions",
    "/talentos",
    "/banco-de-talentos",
}
JOB_ID_QUERY_KEYS = {"gh_jid", "ashby_jid", "jk", "vjk", "jobid", "job_id", "id", "vaga", "req"}
TRACKING_ONLY_QUERY_KEYS = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "ref", "source"}


def validate_application_link(link: str) -> str | None:
    """Return an error reason if `link` is missing, invalid, or a generic non-apply URL."""
    url = link.strip()
    if not url:
        return "missing link"

    parsed = urlparse(url)
    if parsed.scheme.lower() not in {"http", "https"} or not parsed.netloc:
        return "invalid HTTP(S) URL"

    host = (parsed.hostname or "").lower()
    norm_path = (parsed.path or "/").rstrip("/") or "/"
    lower_path = norm_path.lower()
    query_keys = {k.lower() for k in parse_qs(parsed.query).keys()}
    has_job_id_query = bool(query_keys & JOB_ID_QUERY_KEYS)

    if lower_path == "/" and not (query_keys - TRACKING_ONLY_QUERY_KEYS):
        return "generic homepage URL (must be a direct job application URL)"

    if lower_path in GENERIC_CAREER_PATHS and not has_job_id_query:
        return f"generic careers/jobs landing page '{norm_path}' (must be a direct job application URL)"

    if host in {"google.com", "www.google.com", "bing.com", "www.bing.com", "duckduckgo.com"} and lower_path.startswith("/search"):
        return "generic search engine results URL"

    if host.endswith("linkedin.com") and (
        lower_path.startswith("/jobs/search")
        or lower_path.startswith("/jobs/collections")
        or lower_path in {"/jobs", "/"}
    ):
        return "generic LinkedIn job search/landing URL (must be /jobs/view/...)"

    if host.endswith("indeed.com") and lower_path in {"/jobs", "/m/jobs", "/"} and not ({"jk", "vjk"} & query_keys):
        return "generic Indeed search URL (must be a specific posting URL)"

    if host.endswith("gupy.io") and (lower_path in {"/", "/jobs", "/job-search"} or lower_path.startswith("/job-search")):
        return "generic Gupy portal/search URL (must be a direct /job/... URL)"

    if host.endswith("catho.com.br") and lower_path.startswith("/vagas") and not re.search(r"/\d+$", lower_path):
        return "generic Catho category/search URL (must include posting ID)"

    if host.endswith("solides.com.br") and lower_path in {"/", "/vagas"}:
        return "generic Solides listing URL (must be /vaga/<id>)"

    if host.endswith("vagas.com.br") and lower_path.startswith("/vagas-de-"):
        return "generic Vagas.com.br search listing URL"

    return None


def generate_hex_id(existing: Set[str], seed: str | None = None) -> str:
    """Return a unique 6-char lowercase hex ID not present in `existing`."""
    if seed:
        digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()[:6]
        if digest not in existing:
            return digest
    while True:
        candidate = secrets.token_hex(3)
        if candidate not in existing:
            return candidate


def read_csv_rows(csv_path: Path) -> tuple[List[str], List[Dict[str, str]]]:
    """Read header fieldnames and rows from a CSV file."""
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = list(reader.fieldnames or [])
        rows = [{k: (v or "").strip() for k, v in row.items() if k is not None} for row in reader]
    return fieldnames, rows


def write_csv_rows(csv_path: Path, fieldnames: List[str], rows: List[Dict[str, str]]) -> None:
    """Write rows to CSV preserving required columns first."""
    ordered_cols = list(REQUIRED_COLUMNS)
    for col in fieldnames:
        if col not in ordered_cols:
            ordered_cols.append(col)

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=ordered_cols)
        writer.writeheader()
        for row in rows:
            writer.writerow({col: row.get(col, "") for col in ordered_cols})


def ensure_hex_ids(rows: List[Dict[str, str]]) -> int:
    """Populate missing or invalid hex IDs deterministically; return count added."""
    used: Set[str] = {r["id"] for r in rows if HEX_ID_PATTERN.match(r.get("id", ""))}
    added = 0
    for row in rows:
        current = row.get("id", "").lower()
        if HEX_ID_PATTERN.match(current):
            row["id"] = current
            continue
        seed = "|".join(
            [row.get("link", ""), row.get("company_name", ""), row.get("position_name", "")]
        ).strip("|")
        new_id = generate_hex_id(used, seed or None)
        used.add(new_id)
        row["id"] = new_id
        added += 1
    return added


def cmd_init(args: argparse.Namespace) -> int:
    """Create a new timestamped job tracker CSV."""
    slug = re.sub(r"[^a-z0-9]+", "_", args.role_slug.lower()).strip("_") or "jobs"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    target = Path(args.country_dir) / f"job_positions_{slug}_{timestamp}.csv"
    if target.exists():
        print(f"Error: file already exists: {target}", file=sys.stderr)
        return 1
    write_csv_rows(target, REQUIRED_COLUMNS, [])
    print(str(target))
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    """Add or update job rows from a JSON array file."""
    csv_path = Path(args.csv)
    if csv_path.exists():
        fieldnames, existing_rows = read_csv_rows(csv_path)
    else:
        fieldnames, existing_rows = list(REQUIRED_COLUMNS), []

    ensure_hex_ids(existing_rows)
    used_ids: Set[str] = {r["id"] for r in existing_rows}
    by_link: Dict[str, Dict[str, str]] = {
        r["link"]: r for r in existing_rows if r.get("link")
    }

    payload = json.loads(Path(args.json_file).read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        print("Error: JSON input must be an array of job objects.", file=sys.stderr)
        return 1

    inserted = 0
    updated = 0
    skipped_invalid_links: List[Dict[str, str]] = []
    for item in payload:
        link = str(item.get("link", "")).strip()
        link_error = validate_application_link(link)
        if link_error:
            skipped_invalid_links.append(
                {
                    "position_name": str(item.get("position_name", "")).strip(),
                    "company_name": str(item.get("company_name", "")).strip(),
                    "link": link,
                    "reason": link_error,
                }
            )
            print(
                f"Skipping row '{item.get('position_name', '')}' ({item.get('company_name', '')}): {link_error}",
                file=sys.stderr,
            )
            continue

        if link and link in by_link:
            target_row = by_link[link]
            for key, value in item.items():
                if key != "id" and value not in (None, ""):
                    target_row[key] = str(value).strip()
            updated += 1
            continue

        row = {k: str(v).strip() for k, v in item.items() if v is not None}
        raw_id = row.get("id", "").lower()
        if not HEX_ID_PATTERN.match(raw_id) or raw_id in used_ids:
            seed = "|".join(
                [link, row.get("company_name", ""), row.get("position_name", "")]
            ).strip("|")
            raw_id = generate_hex_id(used_ids, seed or None)
        row["id"] = raw_id
        used_ids.add(raw_id)
        existing_rows.append(row)
        if link:
            by_link[link] = row
        inserted += 1

    write_csv_rows(csv_path, fieldnames, existing_rows)
    print(
        json.dumps(
            {
                "csv": str(csv_path),
                "inserted": inserted,
                "updated": updated,
                "skipped_invalid_links": skipped_invalid_links,
                "total": len(existing_rows),
            }
        )
    )
    return 0


def cmd_backfill(args: argparse.Namespace) -> int:
    """Add missing hex IDs and required columns to an existing CSV."""
    csv_path = Path(args.csv)
    fieldnames, rows = read_csv_rows(csv_path)
    added = ensure_hex_ids(rows)
    write_csv_rows(csv_path, fieldnames, rows)
    print(json.dumps({"csv": str(csv_path), "ids_added": added, "total": len(rows)}))
    return 0


def iter_csv_files(root: Path) -> Iterable[Path]:
    """Yield CSV files under root while pruning `olds`/`old` directories."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d.lower() not in {"olds", "old"})
        for name in sorted(filenames):
            if name.lower().endswith(".csv"):
                yield Path(dirpath) / name


def cmd_find(args: argparse.Namespace) -> int:
    """Search for rows matching a hex ID, company, or position query."""
    query = args.query.strip().lower()
    matches = []
    for csv_path in iter_csv_files(Path(args.root)):
        _, rows = read_csv_rows(csv_path)
        for row in rows:
            haystack = " ".join(
                [
                    row.get("id", ""),
                    row.get("company_name", ""),
                    row.get("position_name", ""),
                    row.get("location", ""),
                ]
            ).lower()
            if row.get("id", "").lower() == query or query in haystack:
                matches.append({"file": str(csv_path), **row})

    print(json.dumps(matches, indent=2, ensure_ascii=False))
    return 0 if matches else 1


def cmd_validate(args: argparse.Namespace) -> int:
    """Validate schema, hex ID uniqueness, and direct application links for a CSV."""
    csv_path = Path(args.csv)
    fieldnames, rows = read_csv_rows(csv_path)
    missing_cols = [c for c in ("id", "position_name", "company_name", "link") if c not in fieldnames]
    seen_ids: Set[str] = set()
    bad_ids: List[int] = []
    duplicate_ids: List[str] = []
    invalid_links: List[Dict[str, object]] = []

    for idx, row in enumerate(rows, start=2):
        row_id = row.get("id", "")
        if not HEX_ID_PATTERN.match(row_id):
            bad_ids.append(idx)
        elif row_id in seen_ids:
            duplicate_ids.append(row_id)
        seen_ids.add(row_id)

        link = row.get("link", "")
        link_error = validate_application_link(link)
        if link_error:
            invalid_links.append(
                {
                    "line": idx,
                    "id": row_id,
                    "link": link,
                    "reason": link_error,
                }
            )

    ok = not missing_cols and not bad_ids and not duplicate_ids and not invalid_links
    report = {
        "valid": ok,
        "rows": len(rows),
        "missing_columns": missing_cols,
        "invalid_id_lines": bad_ids,
        "duplicate_ids": duplicate_ids,
        "invalid_or_generic_links": invalid_links,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if ok else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Job opportunity CSV tracker helper.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Create a timestamped job tracker CSV.")
    p_init.add_argument("--country-dir", required=True)
    p_init.add_argument("--role-slug", required=True)
    p_init.set_defaults(func=cmd_init)

    p_add = sub.add_parser("add", help="Add or upsert rows from a JSON array file.")
    p_add.add_argument("--csv", required=True)
    p_add.add_argument("--json-file", required=True)
    p_add.set_defaults(func=cmd_add)

    p_backfill = sub.add_parser("backfill", help="Backfill hex IDs on a legacy CSV.")
    p_backfill.add_argument("--csv", required=True)
    p_backfill.set_defaults(func=cmd_backfill)

    p_find = sub.add_parser("find", help="Find matching rows across 2- Opportunities/.")
    p_find.add_argument("--root", default="2- Opportunities")
    p_find.add_argument("--query", required=True)
    p_find.set_defaults(func=cmd_find)

    p_val = sub.add_parser("validate", help="Validate CSV schema and unique hex IDs.")
    p_val.add_argument("--csv", required=True)
    p_val.set_defaults(func=cmd_validate)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
