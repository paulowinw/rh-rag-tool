#!/usr/bin/env python3
"""Standalone script to read a CSV column in a loop and open URLs in Google Chrome."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
from typing import List, Set
from urllib.parse import unquote, urlparse

DEFAULT_COLUMN = "link"


def resolve_csv_path(raw_path: str) -> Path:
    """Resolve a local filesystem path or file:// URL into a Path."""
    cleaned = raw_path.strip()
    parsed = urlparse(cleaned)
    if parsed.scheme.lower() == "file":
        return Path(unquote(parsed.path)).expanduser()
    return Path(cleaned).expanduser()


def is_valid_http_url(value: str) -> bool:
    """Return True if value is a well-formed HTTP or HTTPS URL."""
    parsed = urlparse(value)
    return parsed.scheme.lower() in {"http", "https"} and bool(parsed.netloc)


def collect_urls(
    csv_path: Path,
    column: str,
    selected_ids: Set[str],
) -> List[str]:
    """Read `column` across CSV rows in a loop and return unique valid URLs."""
    urls: List[str] = []
    seen: Set[str] = set()

    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = reader.fieldnames or []
        if column not in fieldnames:
            raise ValueError(
                f"Column '{column}' not found in {csv_path}. Available columns: {', '.join(fieldnames)}"
            )

        for row_num, row in enumerate(reader, start=2):
            if selected_ids:
                row_id = (row.get("id") or "").strip().lower()
                if row_id not in selected_ids:
                    continue

            raw_url = (row.get(column) or "").strip()
            if not raw_url:
                continue

            if not is_valid_http_url(raw_url):
                print(
                    f"Skipping line {row_num}: invalid HTTP(S) URL '{raw_url}'",
                    file=sys.stderr,
                )
                continue

            if raw_url not in seen:
                seen.add(raw_url)
                urls.append(raw_url)

    return urls


def open_urls_in_chrome(urls: List[str]) -> tuple[str, int]:
    """Open URLs in Google Chrome (falling back to xdg-open if Chrome is absent)."""
    chrome_bin = (
        shutil.which("google-chrome")
        or shutil.which("google-chrome-stable")
        or shutil.which("chromium")
        or shutil.which("chromium-browser")
    )
    if chrome_bin:
        subprocess.Popen([chrome_bin, *urls], start_new_session=True)
        return chrome_bin, len(urls)

    xdg_bin = shutil.which("xdg-open")
    if xdg_bin:
        for url in urls:
            subprocess.Popen([xdg_bin, url], start_new_session=True)
        return xdg_bin, len(urls)

    raise RuntimeError("Neither Google Chrome nor xdg-open was found in PATH.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Open URLs from a job-search CSV column in Google Chrome."
    )
    parser.add_argument(
        "-path",
        "--path",
        required=True,
        help="Path or file:// URL to the CSV file.",
    )
    parser.add_argument(
        "-column",
        "--column",
        default=DEFAULT_COLUMN,
        help=f"CSV column containing URLs to open (default: '{DEFAULT_COLUMN}').",
    )
    parser.add_argument(
        "-ids",
        "--ids",
        default="",
        help="Optional comma-separated hex IDs to filter rows before opening.",
    )
    parser.add_argument(
        "-dry-run",
        "--dry-run",
        action="store_true",
        help="Print resolved URLs as JSON without launching Google Chrome.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    csv_path = resolve_csv_path(args.path)
    if not csv_path.is_file():
        print(f"Error: CSV file not found: {csv_path}", file=sys.stderr)
        return 1

    selected_ids = (
        {item.strip().lower() for item in args.ids.split(",") if item.strip()}
        if args.ids
        else set()
    )

    try:
        urls = collect_urls(csv_path, args.column, selected_ids)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if not urls:
        print("Error: no matching valid URLs found to open.", file=sys.stderr)
        return 1

    if args.dry_run:
        print(
            json.dumps(
                {
                    "csv": str(csv_path),
                    "column": args.column,
                    "count": len(urls),
                    "urls": urls,
                },
                indent=2,
            )
        )
        return 0

    try:
        launcher, count = open_urls_in_chrome(urls)
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(
        json.dumps(
            {
                "opened_with": launcher,
                "csv": str(csv_path),
                "column": args.column,
                "count": count,
            }
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
