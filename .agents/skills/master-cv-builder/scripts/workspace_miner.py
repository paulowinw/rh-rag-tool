#!/usr/bin/env python3
"""Mine populated workspace files (.docx/.md/.txt) to build and validate Master CVs."""

from __future__ import annotations

import argparse
from collections import OrderedDict
import json
import os
from pathlib import Path
import re
import sys

try:
    from docx import Document
except ImportError as exc:  # pragma: no cover
    print(f"Error: python-docx is required ({exc}).", file=sys.stderr)
    sys.exit(2)

SUPPORTED_EXTS = {".docx", ".md", ".txt"}
SKIP_DIR_NAMES = {".agents", ".git", "__pycache__", "node_modules"}
OLD_DIR_NAMES = {"olds", "old", "olds and diverses"}

DEFAULT_SCAN_TARGETS = [
    (".", 0),
    ("My STAR cases", 3),
    ("1- CVs/CV", 3),
    ("1- CVs/2- Brasil", 3),
    ("1- CVs/3- The US", 3),
]

EXTENDED_SCAN_TARGETS = [
    ("1- CVs/1- Irlanda", 3),
    ("1- CVs/Portugal", 3),
]

OLDS_SCAN_TARGETS = [
    ("olds and diverses", 3),
    ("1- CVs/Olds", 3),
]

# Baseline employers/clients known in the workspace; augmented dynamically from gold-standard CVs.
BASELINE_EMPLOYERS: list[str] = []  # Add your verified employers here or discover dynamically from Master CV.


def normalize_text(value: str) -> str:
    """Normalize curly apostrophes/dashes and whitespace for reliable matching."""
    return re.sub(r"\s+", " ", value.replace("’", "'").replace("‘", "'")).strip()


def scan_files(
    root: Path,
    scope: str = "core",
    include_olds: bool = False,
    max_depth_override: int | None = None,
) -> tuple[list[Path], list[Path]]:
    """Return (populated_files, zero_byte_files) without hanging on deep legacy mounts."""
    targets = list(DEFAULT_SCAN_TARGETS)
    if scope == "all":
        targets.extend(EXTENDED_SCAN_TARGETS)
    if include_olds:
        targets.extend(OLDS_SCAN_TARGETS)

    populated: list[Path] = []
    zero_byte: list[Path] = []
    seen: set[Path] = set()

    for rel_target, default_depth in targets:
        base = root / rel_target
        if not base.exists():
            continue
        limit = default_depth if max_depth_override is None else max_depth_override

        def walk(current: Path, depth: int) -> None:
            if depth > limit:
                return
            try:
                with os.scandir(current) as entries:
                    for entry in sorted(entries, key=lambda e: e.name.lower()):
                        name_lower = entry.name.lower()
                        if entry.name.startswith(".") or name_lower in SKIP_DIR_NAMES:
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            if not include_olds and name_lower in OLD_DIR_NAMES:
                                continue
                            if rel_target == "." and depth == 0:
                                # Root scan only inspects files directly in root; folders have explicit targets.
                                continue
                            walk(Path(entry.path), depth + 1)
                        elif entry.is_file(follow_symlinks=False):
                            p = Path(entry.path)
                            if p.suffix.lower() not in SUPPORTED_EXTS or p in seen:
                                continue
                            seen.add(p)
                            size = entry.stat(follow_symlinks=False).st_size
                            if size > 0:
                                populated.append(p)
                            else:
                                zero_byte.append(p)
            except OSError:
                return

        walk(base, 0)

    return populated, zero_byte


def read_file_lines(path: Path) -> list[str]:
    """Extract non-empty text lines from a populated .docx, .md, or .txt file."""
    if path.stat().st_size == 0:
        return []
    suffix = path.suffix.lower()
    if suffix == ".docx":
        doc = Document(str(path))
        lines = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                cells = [cell.text.strip().replace("\n", " ") for cell in row.cells if cell.text.strip()]
                if cells:
                    lines.append(" | ".join(cells))
        return lines
    return [line.strip() for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip()]


def cmd_inventory(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    populated, zero_byte = scan_files(
        root,
        scope=args.scope,
        include_olds=args.include_olds,
        max_depth_override=args.max_depth,
    )
    report = {
        "root": str(root),
        "scope": args.scope,
        "include_olds": args.include_olds,
        "populated_count": len(populated),
        "zero_byte_count": len(zero_byte),
        "populated_files": [
            {"path": str(p.relative_to(root)), "bytes": p.stat().st_size}
            for p in populated
        ],
        "zero_byte_files": [str(p.relative_to(root)) for p in zero_byte],
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


def cmd_extract_all(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    populated, zero_byte = scan_files(
        root,
        scope=args.scope,
        include_olds=args.include_olds,
        max_depth_override=args.max_depth,
    )

    sections: list[str] = [
        "# Workspace Master Experience & Detail Dump",
        "",
        f"- **Populated files mined:** {len(populated)}",
        f"- **Zero-byte cloud-only files skipped:** {len(zero_byte)}",
        "",
    ]
    seen_lines: OrderedDict[str, str] = OrderedDict()

    for path in populated:
        rel = str(path.relative_to(root))
        try:
            lines = read_file_lines(path)
        except Exception as exc:  # noqa: BLE001
            sections.append(f"## {rel}\n\n_Error reading file: {exc}_\n")
            continue

        kept: list[str] = []
        for line in lines:
            if args.dedupe:
                norm = re.sub(r"\s+", " ", line).strip()
                if norm in seen_lines:
                    continue
                seen_lines[norm] = rel
            kept.append(line)

        if kept:
            sections.append(f"## {rel}\n")
            sections.extend(kept)
            sections.append("")

    if zero_byte:
        sections.append("## Skipped Zero-Byte Cloud-Only Files\n")
        sections.extend(f"- `{p.relative_to(root)}`" for p in zero_byte)
        sections.append("")

    output_text = "\n".join(sections)
    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output_text, encoding="utf-8")
        print(json.dumps({"written": str(out_path), "populated_mined": len(populated), "zero_byte_skipped": len(zero_byte)}, indent=2))
    else:
        print(output_text)
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    populated, _ = scan_files(
        root,
        scope=args.scope,
        include_olds=args.include_olds,
        max_depth_override=args.max_depth,
    )
    pattern = re.compile(re.escape(args.query), re.IGNORECASE)

    matches: dict[str, list[str]] = {}
    for path in populated:
        rel = str(path.relative_to(root))
        try:
            lines = read_file_lines(path)
        except Exception:  # noqa: BLE001
            continue
        hits = [line for line in lines if pattern.search(line)]
        if hits:
            matches[rel] = hits

    print(json.dumps({"query": args.query, "matching_files": len(matches), "results": matches}, indent=2, ensure_ascii=False))
    return 0


def discover_employers(root: Path) -> list[str]:
    """Collect baseline employers plus any company headers found in gold-standard CVs."""
    employers = list(BASELINE_EMPLOYERS)
    seen_lower = {normalize_text(e).lower() for e in employers}
    gold_candidates = [
        root / "1- CVs/CV/CVMasterV1.docx",
    ]
    for cv_path in gold_candidates:
        if not cv_path.exists() or cv_path.stat().st_size == 0:
            continue
        lines = read_file_lines(cv_path)
        for idx, line in enumerate(lines):
            if line.startswith("Cargo:") and idx > 0:
                header = lines[idx - 1].split("|")[0].strip()
                norm_header = normalize_text(header).lower()
                # Skip if already covered by a baseline alias.
                if (
                    header
                    and norm_header not in seen_lower
                    and not any(
                        b in norm_header or False
                        for b in seen_lower
                    )
                ):
                    employers.append(header)
                    seen_lower.add(norm_header)
    return employers


def cmd_coverage(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    cv_path = Path(args.cv)
    if not cv_path.is_absolute():
        cv_path = (root / cv_path).resolve()
    if not cv_path.exists() or cv_path.stat().st_size == 0:
        print(f"Error: CV not found or empty: {cv_path}", file=sys.stderr)
        return 1

    text = "\n".join(read_file_lines(cv_path))
    lowered = normalize_text(text).lower()
    employers = discover_employers(root)
    present = []
    missing = []
    for emp in employers:
        norm_emp = normalize_text(emp).lower()
        matched = norm_emp in lowered or False
        (present if matched else missing).append(emp)

    report = {
        "cv": str(cv_path),
        "total_checked_employers": len(employers),
        "present_count": len(present),
        "missing_count": len(missing),
        "present_employers": present,
        "missing_employers": missing,
        "word_count": len(text.split()),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if not missing else 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Mine workspace files and verify Master CV employer coverage.")
    parser.add_argument("--root", default=".", help="Workspace root directory (default: current directory).")
    sub = parser.add_subparsers(dest="command", required=True)

    for name, help_text in [
        ("inventory", "List populated and 0-byte cloud-only files across the workspace."),
        ("extract-all", "Extract text from all populated workspace files."),
        ("search", "Search populated workspace files for a keyword or company."),
    ]:
        p = sub.add_parser(name, help=help_text)
        p.add_argument(
            "--scope",
            choices=("core", "all"),
            default="core",
            help="Scan core folders (root, STAR cases, Brasil, US) or all countries including Irlanda/Portugal.",
        )
        p.add_argument("--include-olds", action="store_true", help="Also scan `olds and diverses/` and `1- CVs/Olds/`.")
        p.add_argument("--max-depth", type=int, default=None, help="Override directory scan depth.")
        if name == "inventory":
            p.set_defaults(func=cmd_inventory)
        elif name == "extract-all":
            p.add_argument("--dedupe", action="store_true", help="Deduplicate identical lines across files.")
            p.add_argument("--output", help="Write Markdown dump to a file instead of stdout.")
            p.set_defaults(func=cmd_extract_all)
        elif name == "search":
            p.add_argument("--query", required=True, help="Case-insensitive substring to search.")
            p.set_defaults(func=cmd_search)

    p_cov = sub.add_parser("coverage", help="Check whether a Master CV covers all known workspace employers.")
    p_cov.add_argument("--cv", required=True, help="Path to the Master CV .docx file.")
    p_cov.set_defaults(func=cmd_coverage)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
