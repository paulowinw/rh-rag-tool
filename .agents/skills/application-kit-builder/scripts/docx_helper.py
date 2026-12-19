#!/usr/bin/env python3
"""Read .docx CVs/STAR cases safely, inspect ATS structure, and compute next CV version."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET

try:
    from docx import Document
    from docx.opc.constants import RELATIONSHIP_TYPE
    from docx.oxml import OxmlElement, parse_xml
    from docx.oxml.ns import nsdecls, qn
except ImportError as exc:  # pragma: no cover
    print(f"Error: python-docx is required ({exc}).", file=sys.stderr)
    sys.exit(2)

CV_VERSION_RE = re.compile(r"^CV[A-Za-z0-9_]+V(\d+)\.docx$", re.IGNORECASE)
PROFILE_HYPERLINKS = {
    "linkedin": "linkedin.com/in/",
    "website": "http",
    "github": "github.com/",
}


def add_hyperlink(
    paragraph,
    url: str,
    text: str | None = None,
    color_hex: str = "1155cc",
    font_name: str = "Montserrat",
    font_size_half_pts: int = 22,
):
    """Append a clickable external hyperlink run to a python-docx paragraph."""
    part = paragraph.part
    r_id = part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)

    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)

    run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")

    if font_name:
        r_fonts = OxmlElement("w:rFonts")
        for attr in ("w:ascii", "w:cs", "w:eastAsia", "w:hAnsi"):
            r_fonts.set(qn(attr), font_name)
        r_pr.append(r_fonts)

    color = OxmlElement("w:color")
    color.set(qn("w:val"), color_hex)
    r_pr.append(color)

    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(font_size_half_pts))
    r_pr.append(sz)
    sz_cs = OxmlElement("w:szCs")
    sz_cs.set(qn("w:val"), str(font_size_half_pts))
    r_pr.append(sz_cs)

    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    r_pr.append(underline)

    run.append(r_pr)
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = text or url
    run.append(t)

    hyperlink.append(run)
    paragraph._p.append(hyperlink)
    return hyperlink


def add_section_separator(paragraph, color_hex: str = "#A0A0A0") -> None:
    """Insert a Word horizontal-rule separator matching the candidate's CV templates."""
    p_pr = paragraph._p.get_or_add_pPr()
    spacing = p_pr.find(qn("w:spacing"))
    if spacing is None:
        spacing = OxmlElement("w:spacing")
        p_pr.append(spacing)
    spacing.set(qn("w:before"), "80")
    spacing.set(qn("w:after"), "40")
    spacing.set(qn("w:line"), "240")
    spacing.set(qn("w:lineRule"), "auto")

    jc = p_pr.find(qn("w:jc"))
    if jc is None:
        jc = OxmlElement("w:jc")
        p_pr.append(jc)
    jc.set(qn("w:val"), "center")

    pict_run = parse_xml(
        f'<w:r {nsdecls("w")} xmlns:v="urn:schemas-microsoft-com:vml" '
        f'xmlns:o="urn:schemas-microsoft-com:office:office">'
        f'<w:pict><v:rect style="width:0.0pt;height:1.5pt" '
        f'o:hr="t" o:hrstd="t" o:hralign="center" '
        f'fillcolor="{color_hex}" stroked="f"/></w:pict></w:r>'
    )
    paragraph._p.append(pict_run)


def inspect_xml_features(path: Path) -> dict:
    """Inspect hyperlinks and section line separators directly from OOXML."""
    w_ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    r_ns = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    o_ns = "urn:schemas-microsoft-com:office:office"
    ns = {"w": w_ns}

    with zipfile.ZipFile(path) as zf:
        doc_root = ET.fromstring(zf.read("word/document.xml"))
        rel_map: dict[str, str] = {}
        if "word/_rels/document.xml.rels" in zf.namelist():
            rels_root = ET.fromstring(zf.read("word/_rels/document.xml.rels"))
            rel_map = {
                el.attrib["Id"]: el.attrib.get("Target", "")
                for el in rels_root
                if "Id" in el.attrib
            }

    hyperlink_targets: list[str] = []
    for hl in doc_root.findall(".//w:hyperlink", ns):
        rid = hl.attrib.get(f"{{{r_ns}}}id")
        if rid and rid in rel_map:
            hyperlink_targets.append(rel_map[rid])

    separators = 0
    for para in doc_root.findall(".//w:body/w:p", ns):
        has_hr_pict = any(
            el.attrib.get(f"{{{o_ns}}}hr") == "t" or "height:1.5pt" in el.attrib.get("style", "")
            for el in para.findall(".//w:pict/*", ns)
        )
        pbdr = para.find(".//w:pPr/w:pBdr", ns)
        has_border_line = False
        if pbdr is not None:
            for child in pbdr:
                if child.attrib.get(f"{{{w_ns}}}val") not in (None, "nil", "none"):
                    has_border_line = True
                    break
        if has_hr_pict or has_border_line:
            separators += 1

    lowered_links = [u.lower() for u in hyperlink_targets]
    profile_links_present = {
        key: (any(url.startswith("http") and "linkedin.com" not in url and "github.com" not in url for url in lowered_links) if key == "website" else any(needle in url for url in lowered_links))
        for key, needle in PROFILE_HYPERLINKS.items()
    }
    return {
        "hyperlinks": hyperlink_targets,
        "profile_links_present": profile_links_present,
        "section_separators": separators,
    }


def measure_page_count(path: Path) -> int | None:
    """Render .docx to PDF via LibreOffice and read page count via pdfinfo, if available."""
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    pdfinfo = shutil.which("pdfinfo")
    if not soffice or not pdfinfo:
        return None

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        profile_uri = (tmp_path / "lo_profile").as_uri()
        lo_env = {**os.environ, "HOME": str(tmp_path)}
        proc = subprocess.run(
            [
                soffice,
                f"-env:UserInstallation={profile_uri}",
                "--headless",
                "--norestore",
                "--convert-to",
                "pdf",
                "--outdir",
                str(tmp_path),
                str(path),
            ],
            capture_output=True,
            text=True,
            timeout=60,
            env=lo_env,
        )
        pdf_file = tmp_path / f"{path.stem}.pdf"
        if proc.returncode != 0 or not pdf_file.exists():
            return None
        info = subprocess.run([pdfinfo, str(pdf_file)], capture_output=True, text=True, timeout=15)
        match = re.search(r"^Pages:\s*(\d+)", info.stdout, re.MULTILINE)
        return int(match.group(1)) if match else None


def load_document_or_exit(path: Path) -> Document:
    """Validate local .docx existence and non-zero size before parsing."""
    if not path.exists():
        print(f"Error: file not found: {path}", file=sys.stderr)
        sys.exit(1)
    if path.stat().st_size == 0:
        print(
            f"CLOUD_ONLY_0_BYTE: '{path}' is 0 bytes (Google Drive cloud-only stub). "
            "Export or sync it locally before reading.",
            file=sys.stderr,
        )
        sys.exit(3)
    return Document(str(path))


def cmd_read(args: argparse.Namespace) -> int:
    """Extract readable plain text from paragraphs and tables."""
    doc = load_document_or_exit(Path(args.path))
    lines = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip().replace("\n", " ") for cell in row.cells if cell.text.strip()]
            if cells:
                lines.append(" | ".join(cells))
    print("\n".join(lines))
    return 0


def cmd_inspect_ats(args: argparse.Namespace) -> int:
    """Inspect .docx structure for common ATS parsing risks."""
    path = Path(args.path)
    doc = load_document_or_exit(path)

    non_empty_paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    word_count = sum(len(t.split()) for t in non_empty_paras)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                word_count += len(cell.text.split())

    header_text = []
    footer_text = []
    for section in doc.sections:
        header_text.extend(p.text.strip() for p in section.header.paragraphs if p.text.strip())
        footer_text.extend(p.text.strip() for p in section.footer.paragraphs if p.text.strip())

    xml_info = inspect_xml_features(path)
    is_master_cv = "master" in str(path).lower()
    page_count = None if args.skip_page_count else measure_page_count(path)

    warnings = []
    if doc.tables:
        warnings.append(f"Document contains {len(doc.tables)} table(s); verify ATS linear reading order.")
    if header_text:
        warnings.append("Header contains text; some ATS parsers ignore content inside document headers.")
    if doc.inline_shapes:
        warnings.append(f"Document contains {len(doc.inline_shapes)} embedded image(s)/shape(s).")
    if xml_info["section_separators"] == 0:
        warnings.append("No horizontal section separator lines detected between CV sections.")
    missing_links = [k for k, ok in xml_info["profile_links_present"].items() if not ok]
    if missing_links:
        warnings.append(
            f"Missing clickable hyperlink(s) for: {', '.join(missing_links)} "
            "(LinkedIn, website your-website.example.com, and GitHub must be hyperlinked)."
        )
    is_us_cv = "3- the us" in str(path).lower()
    max_pages = 2 if is_us_cv else 3
    if page_count is not None and not is_master_cv and page_count > max_pages:
        warnings.append(
            f"CV has {page_count} pages; non-master {'US ' if is_us_cv else ''}CVs must be a maximum of {max_pages} pages."
        )

    report = {
        "file": str(path),
        "bytes": path.stat().st_size,
        "is_master_cv": is_master_cv,
        "page_count": page_count,
        "paragraphs": len(non_empty_paras),
        "tables": len(doc.tables),
        "inline_shapes": len(doc.inline_shapes),
        "section_separators": xml_info["section_separators"],
        "hyperlinks": xml_info["hyperlinks"],
        "profile_links_present": xml_info["profile_links_present"],
        "word_count": word_count,
        "has_header_text": bool(header_text),
        "has_footer_text": bool(footer_text),
        "ats_warnings": warnings,
    }
    print(json.dumps(report, indent=2))
    return 0


def cmd_next_version(args: argparse.Namespace) -> int:
    """Compute next CV<CandidateName>V<n>.docx path inside a target CV directory."""
    directory = Path(args.dir)
    highest = 0
    existing = []
    if directory.exists():
        for entry in sorted(directory.iterdir()):
            match = CV_VERSION_RE.match(entry.name)
            if match:
                existing.append(entry.name)
                highest = max(highest, int(match.group(1)))

    next_num = highest + 1
    next_name = f"CVModelV{next_num}.docx"
    result = {
        "directory": str(directory),
        "existing_versions": existing,
        "highest_version": highest,
        "next_version": next_num,
        "next_path": str(directory / next_name),
    }
    print(json.dumps(result, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Safe .docx reader, ATS inspector, and CV version helper.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_read = sub.add_parser("read", help="Read text from a local .docx file.")
    p_read.add_argument("path")
    p_read.set_defaults(func=cmd_read)

    p_ats = sub.add_parser("inspect-ats", help="Inspect .docx structure for ATS risks, separators, hyperlinks, and page count.")
    p_ats.add_argument("path")
    p_ats.add_argument("--skip-page-count", action="store_true", help="Skip LibreOffice PDF rendering for page count.")
    p_ats.set_defaults(func=cmd_inspect_ats)

    p_next = sub.add_parser("next-version", help="Compute next CV<CandidateName>V<n>.docx path.")
    p_next.add_argument("dir")
    p_next.set_defaults(func=cmd_next_version)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
