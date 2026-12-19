#!/usr/bin/env python3
"""Isolated CV Builder & Validator for 2-3 page non-master CVs."""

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
DEFAULT_BRASIL_TEMPLATE = Path("1- CVs/CV/CVMasterV1.docx")
DEFAULT_US_TEMPLATE = Path("1- CVs/3- The US/MultiLang/CVTemplateV2.docx")
PROFILE_HYPERLINKS = {
    "linkedin": "linkedin.com/in/",
    "website": "http",
    "github": "github.com/",
}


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


def _set_spacing(
    paragraph,
    before: int = 0,
    after: int = 20,
    line: int = 240,
    line_rule: str = "auto",
    jc: str | None = None,
) -> None:
    """Configure OOXML paragraph spacing and optional alignment."""
    p_pr = paragraph._p.get_or_add_pPr()
    if jc:
        jc_el = p_pr.find(qn("w:jc"))
        if jc_el is None:
            jc_el = OxmlElement("w:jc")
            p_pr.append(jc_el)
        jc_el.set(qn("w:val"), jc)

    spacing = p_pr.find(qn("w:spacing"))
    if spacing is None:
        spacing = OxmlElement("w:spacing")
        p_pr.append(spacing)
    spacing.set(qn("w:before"), str(before))
    spacing.set(qn("w:after"), str(after))
    spacing.set(qn("w:line"), str(line))
    spacing.set(qn("w:lineRule"), line_rule)


def _set_bullet(paragraph, num_id: int = 1, ilvl: int = 0) -> None:
    """Attach OOXML list numbering to a paragraph."""
    p_pr = paragraph._p.get_or_add_pPr()
    num_pr = p_pr.find(qn("w:numPr"))
    if num_pr is None:
        num_pr = OxmlElement("w:numPr")
        p_pr.append(num_pr)
    ilvl_el = OxmlElement("w:ilvl")
    ilvl_el.set(qn("w:val"), str(ilvl))
    num_id_el = OxmlElement("w:numId")
    num_id_el.set(qn("w:val"), str(num_id))
    num_pr.append(ilvl_el)
    num_pr.append(num_id_el)


def _add_run(
    paragraph,
    text: str,
    *,
    font_name: str = "Montserrat",
    size_half_pts: int = 22,
    bold: bool = False,
    italic: bool = False,
    underline: bool = False,
    color_hex: str | None = None,
    char_spacing: int | None = None,
) -> None:
    """Append a styled run matching the active regional template."""
    run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")

    r_fonts = OxmlElement("w:rFonts")
    r_fonts.set(qn("w:ascii"), font_name)
    r_fonts.set(qn("w:hAnsi"), font_name)
    r_fonts.set(qn("w:cs"), font_name)
    r_fonts.set(qn("w:eastAsia"), font_name)
    r_pr.append(r_fonts)

    b = OxmlElement("w:b")
    if not bold:
        b.set(qn("w:val"), "0")
    r_pr.append(b)

    i = OxmlElement("w:i")
    if not italic:
        i.set(qn("w:val"), "0")
    r_pr.append(i)

    if color_hex:
        c = OxmlElement("w:color")
        c.set(qn("w:val"), color_hex)
        r_pr.append(c)

    if char_spacing is not None:
        sp = OxmlElement("w:spacing")
        sp.set(qn("w:val"), str(char_spacing))
        r_pr.append(sp)

    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(size_half_pts))
    r_pr.append(sz)

    sz_cs = OxmlElement("w:szCs")
    sz_cs.set(qn("w:val"), str(size_half_pts))
    r_pr.append(sz_cs)

    if underline:
        u = OxmlElement("w:u")
        u.set(qn("w:val"), "single")
        r_pr.append(u)

    run.append(r_pr)
    t = OxmlElement("w:t")
    if text.startswith(" ") or text.endswith(" "):
        t.set(qn("xml:space"), "preserve")
    t.text = text
    run.append(t)
    paragraph._p.append(run)


def _add_tab(paragraph, *, font_name: str = "Arial", size_half_pts: int = 20, bold: bool = False) -> None:
    """Append a <w:tab/> run inside a paragraph."""
    run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    r_fonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        r_fonts.set(qn(attr), font_name)
    r_pr.append(r_fonts)
    if bold:
        b = OxmlElement("w:b")
        r_pr.append(b)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(size_half_pts))
    r_pr.append(sz)
    sz_cs = OxmlElement("w:szCs")
    sz_cs.set(qn("w:val"), str(size_half_pts))
    r_pr.append(sz_cs)
    run.append(r_pr)
    run.append(OxmlElement("w:tab"))
    paragraph._p.append(run)


def _set_us_indents(paragraph, *, is_bullet: bool = False) -> None:
    """Apply MultiLang V2 negative indents preserving the 0.125-inch page borders."""
    p_pr = paragraph._p.get_or_add_pPr()
    ind = p_pr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind")
        p_pr.append(ind)
    for attr in ("w:left", "w:right", "w:firstLine", "w:hanging"):
        if qn(attr) in ind.attrib:
            del ind.attrib[qn(attr)]
    if is_bullet:
        ind.set(qn("w:left"), "-900")
        ind.set(qn("w:right"), "-1260")
        ind.set(qn("w:hanging"), "360")
    else:
        ind.set(qn("w:left"), "-1260")
        ind.set(qn("w:right"), "-1260")
        ind.set(qn("w:firstLine"), "0")


def _set_us_tabs(paragraph, stops: list[tuple[str, int]]) -> None:
    """Attach explicit OOXML tab stops relative to the section left margin."""
    p_pr = paragraph._p.get_or_add_pPr()
    tabs = p_pr.find(qn("w:tabs"))
    if tabs is not None:
        p_pr.remove(tabs)
    tabs = OxmlElement("w:tabs")
    for align, pos in stops:
        tab = OxmlElement("w:tab")
        tab.set(qn("w:val"), align)
        tab.set(qn("w:pos"), str(pos))
        tabs.append(tab)
    p_pr.append(tabs)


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
    """Insert a Word horizontal-rule separator matching MasterPHPTechLead."""
    _set_spacing(paragraph, before=80, after=40, line=240, jc="center")
    pict_run = parse_xml(
        f'<w:r {nsdecls("w")} xmlns:v="urn:schemas-microsoft-com:vml" '
        f'xmlns:o="urn:schemas-microsoft-com:office:office">'
        f'<w:pict><v:rect style="width:0.0pt;height:1.5pt" '
        f'o:hr="t" o:hrstd="t" o:hralign="center" '
        f'fillcolor="{color_hex}" stroked="f"/></w:pict></w:r>'
    )
    paragraph._p.append(pict_run)


def _clear_body_keep_sectpr(doc: Document) -> None:
    """Remove all body children except w:sectPr while keeping template styles/fonts/numbering."""
    body = doc._body._body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)


def _add_section_heading(doc: Document, title: str) -> None:
    p = doc.add_paragraph()
    _set_spacing(p, before=80, after=60, line=240, jc="left")
    _add_run(p, title, font_name="Arial", size_half_pts=36, bold=True, color_hex="000000")


def _new_body_paragraph(doc: Document):
    """Add a normal paragraph before sectPr."""
    return doc.add_paragraph()


def _add_us_spacer(doc: Document, size_half_pts: int = 6) -> None:
    """Append an empty spacer paragraph matching MultiLang V2 spacing."""
    p = doc.add_paragraph()
    _set_us_indents(p, is_bullet=False)
    p_pr = p._p.get_or_add_pPr()
    r_pr = OxmlElement("w:rPr")
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(size_half_pts))
    sz_cs = OxmlElement("w:szCs")
    sz_cs.set(qn("w:val"), str(size_half_pts))
    r_pr.append(sz)
    r_pr.append(sz_cs)
    p_pr.append(r_pr)


def _add_us_separator(doc: Document, color_hex: str = "#A0A0A0") -> None:
    """Insert a full-width MultiLang V2 horizontal-rule separator."""
    p = doc.add_paragraph()
    _set_us_indents(p, is_bullet=False)
    _set_spacing(p, before=40, after=40, line=240, jc="center")
    pict_run = parse_xml(
        f'<w:r {nsdecls("w")} xmlns:v="urn:schemas-microsoft-com:vml" '
        f'xmlns:o="urn:schemas-microsoft-com:office:office">'
        f'<w:pict><v:rect style="width:0.0pt;height:1.5pt" '
        f'o:hr="t" o:hrstd="t" o:hralign="center" '
        f'fillcolor="{color_hex}" stroked="f"/></w:pict></w:r>'
    )
    p._p.append(pict_run)


def _add_us_heading(doc: Document, title: str) -> None:
    """Append a 15pt Bold Arial section heading with MultiLang V2 page borders."""
    p = doc.add_paragraph()
    _set_us_indents(p, is_bullet=False)
    _set_spacing(p, before=40, after=40, line=276)
    _add_run(p, title, font_name="Arial", size_half_pts=30, bold=True, char_spacing=0)


def build_us_multilang_v2(spec: dict, output_path: Path, template_path: Path) -> dict:
    """Build a <=2 page US CV cloning MultiLang/CVTemplateV2.docx exclusively."""
    doc = load_document_or_exit(template_path)
    _clear_body_keep_sectpr(doc)

    header = spec["header"]
    sections = spec["sections"]

    # 1. Header (3 compact lines preserving MultiLang V2 layout + all profile links)
    p_h0 = doc.add_paragraph()
    _set_us_indents(p_h0)
    _set_spacing(p_h0, before=0, after=0, line=276)
    _set_us_tabs(p_h0, [("right", 10620)])
    _add_tab(p_h0, font_name="Arial", size_half_pts=20)
    website_url = header["website"]
    website_label = website_url.replace("https://", "").replace("http://", "").rstrip("/")
    add_hyperlink(p_h0, website_url, website_label, font_name="Arial", font_size_half_pts=20)

    p_h1 = doc.add_paragraph()
    _set_us_indents(p_h1)
    _set_spacing(p_h1, before=0, after=0, line=276)
    _set_us_tabs(p_h1, [("right", 10620)])
    _add_run(p_h1, header["name"], font_name="Arial", size_half_pts=34, bold=True, char_spacing=0)
    _add_tab(p_h1, font_name="Arial", size_half_pts=20)
    add_hyperlink(p_h1, f"mailto:{header['email']}", header["email"], font_name="Arial", font_size_half_pts=20)

    p_h2 = doc.add_paragraph()
    _set_us_indents(p_h2)
    _set_spacing(p_h2, before=0, after=0, line=276)
    _set_us_tabs(p_h2, [("right", 10620)])
    if header.get("location_line") or header.get("phone"):
        left_meta = " | ".join(x for x in (header.get("location_line"), header.get("phone")) if x)
        _add_run(p_h2, left_meta, font_name="Arial", size_half_pts=20, char_spacing=0)
    _add_tab(p_h2, font_name="Arial", size_half_pts=20)
    linkedin_url = header["linkedin"]
    linkedin_label = linkedin_url.replace("https://", "").replace("http://", "").rstrip("/")
    add_hyperlink(p_h2, linkedin_url, linkedin_label, font_name="Arial", font_size_half_pts=20)
    if header.get("github"):
        _add_run(p_h2, "  |  ", font_name="Arial", size_half_pts=20, char_spacing=0)
        github_url = header["github"]
        github_label = github_url.replace("https://", "").replace("http://", "").rstrip("/")
        add_hyperlink(p_h2, github_url, github_label, font_name="Arial", font_size_half_pts=20)

    # 2. Education
    _add_us_separator(doc)
    _add_us_heading(doc, sections.get("education_title", "Education"))
    for item in sections["education_items"]:
        p_ed = doc.add_paragraph()
        _set_us_indents(p_ed)
        _set_spacing(p_ed, before=0, after=0, line=276)
        if isinstance(item, dict):
            _add_run(p_ed, f"{item['lead'].rstrip()} ", font_name="Arial", size_half_pts=20, bold=True, char_spacing=0)
            _add_run(p_ed, item["text"], font_name="Arial", size_half_pts=20, char_spacing=0)
        else:
            _add_run(p_ed, str(item), font_name="Arial", size_half_pts=20, char_spacing=0)

    # 3. Experience
    _add_us_separator(doc)
    _add_us_heading(doc, sections.get("experience_title", "Experience"))
    experiences = sections["experiences"]
    for idx, exp in enumerate(experiences):
        p_role = doc.add_paragraph()
        _set_us_indents(p_role)
        _set_spacing(p_role, before=0, after=20, line=276)
        _set_us_tabs(p_role, [("center", 4680), ("right", 10620)])
        _add_run(p_role, exp["role"], font_name="Arial", size_half_pts=20, bold=True, char_spacing=0)
        _add_tab(p_role, font_name="Arial", size_half_pts=20, bold=True)
        _add_run(p_role, exp["company"], font_name="Arial", size_half_pts=20, bold=True, char_spacing=0)
        _add_tab(p_role, font_name="Arial", size_half_pts=20, bold=True)
        _add_run(p_role, exp["period"], font_name="Arial", size_half_pts=20, bold=True, char_spacing=0)

        for bullet in exp.get("bullets", []):
            p_b = doc.add_paragraph()
            _set_bullet(p_b, num_id=2, ilvl=0)
            _set_spacing(p_b, before=0, after=0, line=276)
            _set_us_indents(p_b, is_bullet=True)
            if isinstance(bullet, dict):
                _add_run(p_b, f"{bullet['lead'].rstrip()} ", font_name="Arial", size_half_pts=20, bold=True, char_spacing=0)
                _add_run(p_b, bullet["text"], font_name="Arial", size_half_pts=20, char_spacing=0)
            else:
                _add_run(p_b, str(bullet), font_name="Arial", size_half_pts=20, char_spacing=0)

        if exp.get("leveraged_knowledge"):
            p_lk = doc.add_paragraph()
            _set_bullet(p_lk, num_id=2, ilvl=0)
            _set_spacing(p_lk, before=0, after=0, line=276)
            _set_us_indents(p_lk, is_bullet=True)
            _add_run(p_lk, "Leveraged knowledge", font_name="Arial", size_half_pts=20, underline=True, char_spacing=0)
            _add_run(p_lk, f" in {exp['leveraged_knowledge']}", font_name="Arial", size_half_pts=20, char_spacing=0)

        if idx < len(experiences) - 1:
            _add_us_spacer(doc, size_half_pts=20)

    # 4. Projects (or Projects and Highlights)
    projects_title = sections.get("projects_title", "Projects and Highlights")
    _add_us_separator(doc)
    _add_us_heading(doc, projects_title)
    projects = sections.get("projects") or []
    for idx, proj in enumerate(projects):
        p_pt = doc.add_paragraph()
        _set_us_indents(p_pt)
        _set_spacing(p_pt, before=0, after=0, line=276)
        _add_run(p_pt, proj["title"], font_name="Arial", size_half_pts=20, bold=True, char_spacing=0)
        if proj.get("url"):
            url_label = proj.get("url_label") or proj["url"].replace("https://", "").replace("http://", "").rstrip("/")
            _add_run(p_pt, " (", font_name="Arial", size_half_pts=20, bold=True, char_spacing=0)
            add_hyperlink(p_pt, proj["url"], url_label, font_name="Arial", font_size_half_pts=20)
            _add_run(p_pt, ")", font_name="Arial", size_half_pts=20, bold=True, char_spacing=0)

        for bullet in proj.get("bullets", []):
            p_pb = doc.add_paragraph()
            _set_bullet(p_pb, num_id=1, ilvl=0)
            _set_spacing(p_pb, before=0, after=0, line=276)
            _set_us_indents(p_pb, is_bullet=True)
            _add_run(p_pb, str(bullet), font_name="Arial", size_half_pts=20, char_spacing=0)

        if idx < len(projects) - 1:
            _add_us_spacer(doc, size_half_pts=6)

    # 5. Skills
    _add_us_separator(doc)
    _add_us_heading(doc, sections.get("skills_title", "Skills"))
    for skill_line in sections.get("skills", []):
        p_sk = doc.add_paragraph()
        _set_us_indents(p_sk)
        _set_spacing(p_sk, before=0, after=0, line=276)
        if isinstance(skill_line, list):
            for pair_idx, item in enumerate(skill_line):
                if pair_idx > 0:
                    _add_run(p_sk, "   ", font_name="Arial", size_half_pts=20, char_spacing=0)
                _add_run(p_sk, f"{item['lead'].rstrip()} ", font_name="Arial", size_half_pts=20, bold=True, char_spacing=0)
                _add_run(p_sk, item["text"], font_name="Arial", size_half_pts=20, char_spacing=0)
        elif isinstance(skill_line, dict):
            _add_run(p_sk, f"{skill_line['lead'].rstrip()} ", font_name="Arial", size_half_pts=20, bold=True, char_spacing=0)
            _add_run(p_sk, skill_line["text"], font_name="Arial", size_half_pts=20, char_spacing=0)
        else:
            _add_run(p_sk, str(skill_line), font_name="Arial", size_half_pts=20, char_spacing=0)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    return validate_cv(output_path)


def build_from_spec(spec: dict, output_path: Path, allow_overwrite: bool = False) -> dict:
    """Build a .docx CV from a JSON spec using the regional template."""
    if output_path.exists() and not allow_overwrite:
        print(
            f"Error: '{output_path}' already exists. Strict versioning forbids overwriting.",
            file=sys.stderr,
        )
        sys.exit(4)

    is_us_template = (
        spec.get("style_preset") == "us_multilang_v2"
        or "3- the us" in str(spec.get("template") or "").lower()
        or "3- the us" in str(output_path).lower()
    )
    if is_us_template:
        tpl = Path(spec.get("template") or DEFAULT_US_TEMPLATE)
        if tpl != DEFAULT_US_TEMPLATE:
            print(
                f"Error: US CVs must use '{DEFAULT_US_TEMPLATE}' exclusively as template (got '{tpl}').",
                file=sys.stderr,
            )
            sys.exit(6)
        return build_us_multilang_v2(spec, output_path, tpl)

    template_path = Path(spec.get("template") or DEFAULT_BRASIL_TEMPLATE)
    doc = load_document_or_exit(template_path)
    _clear_body_keep_sectpr(doc)

    body_font = "Montserrat"
    heading_font = "Arial"
    body_sz = 22
    meta_sz = 22
    heading_sz = 36
    name_sz = 36

    header = spec["header"]
    sections = spec["sections"]
    labels = spec.get("labels", {})
    role_label = labels.get("role", "Role:" if is_us_template else "Cargo:")
    period_label = labels.get("period", "Period:" if is_us_template else "Período:")
    activities_label = labels.get("activities", "Activities:" if is_us_template else "Atividades:")
    phone_label = labels.get("phone", "Phone:" if is_us_template else "Tel.:")
    cnh_label = labels.get("cnh", "CNH:")
    email_label = labels.get("email", "Email:" if is_us_template else "E-mail:")
    website_label = labels.get("website", "Website/Blog:" if is_us_template else "Blog/Site:")

    # 1. Contact Header (Body only)
    p_name = _new_body_paragraph(doc)
    _set_spacing(p_name, before=0, after=40 if is_us_template else 20)
    _add_run(p_name, header["name"], font_name=body_font, size_half_pts=name_sz, bold=True)

    p_loc = _new_body_paragraph(doc)
    _set_spacing(p_loc, before=0, after=40 if is_us_template else 20)
    _add_run(p_loc, f"{header['location_line']} | ", font_name=body_font, size_half_pts=meta_sz)
    _add_run(p_loc, f"{phone_label} ", font_name=body_font, size_half_pts=meta_sz, bold=True)
    _add_run(p_loc, header["phone"], font_name=body_font, size_half_pts=meta_sz)
    if header.get("cnh"):
        _add_run(p_loc, " | ", font_name=body_font, size_half_pts=meta_sz)
        _add_run(p_loc, f"{cnh_label} ", font_name=body_font, size_half_pts=meta_sz, bold=True)
        _add_run(p_loc, header["cnh"], font_name=body_font, size_half_pts=meta_sz)

    p_email = _new_body_paragraph(doc)
    _set_spacing(p_email, before=0, after=40 if is_us_template else 20)
    _add_run(p_email, f"{email_label} ", font_name=body_font, size_half_pts=meta_sz, bold=True)
    add_hyperlink(p_email, f"mailto:{header['email']}", header["email"], font_name=body_font, font_size_half_pts=meta_sz)

    p_links = _new_body_paragraph(doc)
    _set_spacing(p_links, before=0, after=80 if is_us_template else 40)
    _add_run(p_links, "LinkedIn: ", font_name=body_font, size_half_pts=meta_sz, bold=True)
    add_hyperlink(p_links, header["linkedin"], header["linkedin"], font_name=body_font, font_size_half_pts=meta_sz)
    _add_run(p_links, " | ", font_name=body_font, size_half_pts=meta_sz)
    _add_run(p_links, f"{website_label} ", font_name=body_font, size_half_pts=meta_sz, bold=True)
    add_hyperlink(p_links, header["website"], header["website"], font_name=body_font, font_size_half_pts=meta_sz)
    _add_run(p_links, " | ", font_name=body_font, size_half_pts=meta_sz)
    _add_run(p_links, "GitHub: ", font_name=body_font, size_half_pts=meta_sz, bold=True)
    add_hyperlink(p_links, header["github"], header["github"], font_name=body_font, font_size_half_pts=meta_sz)

    # 2. Summary
    add_section_separator(_new_body_paragraph(doc))
    p_sum_h = _new_body_paragraph(doc)
    _set_spacing(p_sum_h, before=80, after=60, line=240, jc="left")
    _add_run(p_sum_h, sections["summary_title"], font_name=heading_font, size_half_pts=heading_sz, bold=True, color_hex="000000")
    for para_text in sections["summary_paragraphs"]:
        p = _new_body_paragraph(doc)
        _set_spacing(p, before=0, after=40, line=276 if is_us_template else 240)
        _add_run(p, para_text, font_name=body_font, size_half_pts=body_sz)

    # 3. Education
    add_section_separator(_new_body_paragraph(doc))
    p_edu_h = _new_body_paragraph(doc)
    _set_spacing(p_edu_h, before=80, after=60, line=240, jc="left")
    _add_run(p_edu_h, sections["education_title"], font_name=heading_font, size_half_pts=heading_sz, bold=True, color_hex="000000")
    for item in sections["education_items"]:
        p = _new_body_paragraph(doc)
        _set_spacing(p, before=0, after=20)
        _add_run(p, item, font_name=body_font, size_half_pts=body_sz)

    # 4. Professional Experience
    add_section_separator(_new_body_paragraph(doc))
    p_exp_h = _new_body_paragraph(doc)
    _set_spacing(p_exp_h, before=80, after=60, line=240, jc="left")
    _add_run(p_exp_h, sections["experience_title"], font_name=heading_font, size_half_pts=heading_sz, bold=True, color_hex="000000")
    experiences = sections["experiences"]
    for idx, exp in enumerate(experiences):
        bullets = exp.get("bullets", [])
        if not (3 <= len(bullets) <= 4):
            print(
                f"Warning: '{exp['company_line']}' has {len(bullets)} bullet(s); "
                "cv-builder rule requires 3-4 bullets per job experience.",
                file=sys.stderr,
            )

        p_comp = _new_body_paragraph(doc)
        _set_spacing(p_comp, before=40, after=10, jc="both")
        _add_run(p_comp, exp["company_line"], font_name=heading_font if is_us_template else body_font, size_half_pts=22, bold=True)

        p_role = _new_body_paragraph(doc)
        _set_spacing(p_role, before=0, after=10, jc="both")
        _add_run(p_role, f"{role_label} ", font_name=body_font, size_half_pts=meta_sz, bold=True)
        _add_run(p_role, exp["role"], font_name=body_font, size_half_pts=meta_sz)

        p_period = _new_body_paragraph(doc)
        _set_spacing(p_period, before=0, after=10, jc="both")
        _add_run(p_period, f"{period_label} ", font_name=body_font, size_half_pts=meta_sz, bold=True)
        _add_run(p_period, exp["period"], font_name=body_font, size_half_pts=meta_sz)

        p_act = _new_body_paragraph(doc)
        _set_spacing(p_act, before=0, after=20, jc="both")
        _add_run(p_act, activities_label, font_name=body_font, size_half_pts=meta_sz, bold=True)

        for bullet in bullets:
            p_b = _new_body_paragraph(doc)
            _set_spacing(p_b, before=0, after=30, line=264 if is_us_template else 240, jc="both")
            _set_bullet(p_b, num_id=1, ilvl=0)
            if isinstance(bullet, dict):
                lead = bullet["lead"].rstrip()
                _add_run(p_b, f"{lead} ", font_name=body_font, size_half_pts=body_sz, bold=True)
                _add_run(p_b, bullet["text"], font_name=body_font, size_half_pts=body_sz)
            else:
                _add_run(p_b, str(bullet), font_name=body_font, size_half_pts=body_sz)

        if idx < len(experiences) - 1:
            p_sp = _new_body_paragraph(doc)
            _set_spacing(p_sp, before=0, after=20)

    # 5. Optional Highlights
    highlights = sections.get("highlights") or []
    if highlights:
        add_section_separator(_new_body_paragraph(doc))
        p_hl_h = _new_body_paragraph(doc)
        _set_spacing(p_hl_h, before=80, after=60, line=240, jc="left")
        _add_run(p_hl_h, sections.get("highlights_title", "KEY ACCOMPLISHMENTS" if is_us_template else "DESTAQUES"), font_name=heading_font, size_half_pts=heading_sz, bold=True, color_hex="000000")
        for item in highlights:
            p_h = _new_body_paragraph(doc)
            _set_spacing(p_h, before=0, after=30, line=264 if is_us_template else 240, jc="both")
            _set_bullet(p_h, num_id=1, ilvl=0)
            if isinstance(item, dict):
                _add_run(p_h, f"{item['lead'].rstrip()} ", font_name=body_font, size_half_pts=body_sz, bold=True)
                _add_run(p_h, item["text"], font_name=body_font, size_half_pts=body_sz)
            else:
                _add_run(p_h, str(item), font_name=body_font, size_half_pts=body_sz)

    # 6. Optional Skills
    skills = sections.get("skills") or []
    if skills:
        add_section_separator(_new_body_paragraph(doc))
        p_sk_h = _new_body_paragraph(doc)
        _set_spacing(p_sk_h, before=80, after=60, line=240, jc="left")
        _add_run(
            p_sk_h,
            sections.get("skills_title", "TECHNICAL SKILLS" if is_us_template else "COMPETÊNCIAS TÉCNICAS E DE LIDERANÇA"),
            font_name=heading_font,
            size_half_pts=heading_sz,
            bold=True,
            color_hex="000000",
        )
        for item in skills:
            p_s = _new_body_paragraph(doc)
            _set_spacing(p_s, before=0, after=30, jc="both")
            _set_bullet(p_s, num_id=1, ilvl=0)
            if isinstance(item, dict):
                _add_run(p_s, f"{item['lead'].rstrip()} ", font_name=body_font, size_half_pts=body_sz, bold=True)
                _add_run(p_s, item["text"], font_name=body_font, size_half_pts=body_sz)
            else:
                _add_run(p_s, str(item), font_name=body_font, size_half_pts=body_sz)

    # 7. Optional Courses
    courses = sections.get("courses") or []
    if courses:
        add_section_separator(_new_body_paragraph(doc))
        p_co_h = _new_body_paragraph(doc)
        _set_spacing(p_co_h, before=80, after=60, line=240, jc="left")
        _add_run(p_co_h, sections.get("courses_title", "CERTIFICATIONS & COURSES" if is_us_template else "CURSOS E CERTIFICAÇÕES"), font_name=heading_font, size_half_pts=heading_sz, bold=True, color_hex="000000")
        for course in courses:
            p_c = _new_body_paragraph(doc)
            _set_spacing(p_c, before=0, after=15)
            _add_run(p_c, course, font_name=body_font, size_half_pts=body_sz)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    return validate_cv(output_path)


def measure_page_count(path: Path) -> int | None:
    """Render .docx to PDF via LibreOffice and read page count via pdfinfo."""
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


def inspect_xml_features(path: Path) -> dict:
    """Inspect hyperlinks, separators, font sizes, and job bullet counts from OOXML."""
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
    font_size_violations: list[dict] = []
    experiences_bullet_counts: list[dict] = []

    in_experience = False
    current_company: str | None = None
    in_bullets = False
    bullet_count = 0

    def flush_role() -> None:
        nonlocal current_company, in_bullets, bullet_count
        if current_company is not None:
            experiences_bullet_counts.append(
                {"company": current_company, "bullets": bullet_count}
            )
        current_company = None
        in_bullets = False
        bullet_count = 0

    is_us = "3- the us" in str(path).lower()
    min_sz_half_pts = 20 if is_us else 22
    section_headings: list[str] = []
    us_border_indents_ok = True

    sect_pr = doc_root.find(f".//w:body/w:sectPr", ns)
    pg_mar = sect_pr.find("w:pgMar", ns) if sect_pr is not None else None
    us_margins_ok = (
        pg_mar is not None
        and pg_mar.attrib.get(f"{{{w_ns}}}top") == "288"
        and pg_mar.attrib.get(f"{{{w_ns}}}bottom") == "288"
        and pg_mar.attrib.get(f"{{{w_ns}}}left") == "1440"
        and pg_mar.attrib.get(f"{{{w_ns}}}right") == "1440"
    )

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

        texts = [t.text or "" for t in para.findall(".//w:t", ns)]
        full_text = "".join(texts).strip()
        has_num = para.find(".//w:pPr/w:numPr", ns) is not None
        has_tab = para.find(".//w:tab", ns) is not None

        if is_us and full_text:
            ind_el = para.find(".//w:pPr/w:ind", ns)
            expected_left = "-900" if has_num else "-1260"
            if ind_el is None or ind_el.attrib.get(f"{{{w_ns}}}left") != expected_left or ind_el.attrib.get(f"{{{w_ns}}}right") != "-1260":
                us_border_indents_ok = False

        max_sz_on_para = 0
        for run in para.findall(".//w:r", ns):
            run_text = "".join(t.text or "" for t in run.findall(".//w:t", ns)).strip()
            if not run_text:
                continue
            sz_el = run.find(".//w:rPr/w:sz", ns)
            if sz_el is not None:
                val = int(sz_el.attrib.get(f"{{{w_ns}}}val", str(min_sz_half_pts)))
                max_sz_on_para = max(max_sz_on_para, val)
                if val < min_sz_half_pts:
                    font_size_violations.append(
                        {"text": run_text[:60], "pt": val / 2.0}
                    )

        is_heading_size = (max_sz_on_para == 30) if is_us else (max_sz_on_para >= 36)
        if full_text and not has_num and is_heading_size:
            section_headings.append(full_text)

        upper_text = full_text.upper()
        if upper_text in ("EXPERIÊNCIA PROFISSIONAL", "PROFESSIONAL EXPERIENCE", "EXPERIENCE"):
            in_experience = True
            continue
        if in_experience and upper_text in (
            "DESTAQUES",
            "KEY ACCOMPLISHMENTS",
            "COMPETÊNCIAS TÉCNICAS E DE LIDERANÇA",
            "TECHNICAL SKILLS",
            "CURSOS E CERTIFICAÇÕES",
            "CERTIFICATIONS & COURSES",
            "PROJECTS",
            "PROJECTS AND HIGHLIGHTS",
            "SKILLS",
        ):
            flush_role()
            in_experience = False
            continue

        if in_experience and full_text:
            if full_text.startswith(("Cargo:", "Role:", "Período:", "Period:")):
                continue
            if full_text in ("Atividades:", "Activities:"):
                in_bullets = True
                continue
            if has_num and (in_bullets or is_us):
                bullet_count += 1
            elif not has_num and (("|" in full_text) or (is_us and has_tab)):
                flush_role()
                current_company = full_text.replace("\t", " | ")

    flush_role()

    lowered_links = [u.lower() for u in hyperlink_targets]
    profile_links_present = {
        key: (any(url.startswith("http") and "linkedin.com" not in url and "github.com" not in url for url in lowered_links) if key == "website" else any(needle in url for url in lowered_links))
        for key, needle in PROFILE_HYPERLINKS.items()
    }
    profile_links_present["email"] = any(u.startswith("mailto:") for u in lowered_links)

    return {
        "hyperlinks": hyperlink_targets,
        "profile_links_present": profile_links_present,
        "section_separators": separators,
        "section_headings": section_headings,
        "us_margins_ok": us_margins_ok,
        "us_border_indents_ok": us_border_indents_ok,
        "font_size_violations": font_size_violations,
        "experiences_bullet_counts": experiences_bullet_counts,
    }


def validate_cv(path: Path, skip_page_count: bool = False) -> dict:
    """Validate regional page count, font sizes, bullet counts, separators, borders, and hyperlinks."""
    doc = load_document_or_exit(path)
    non_empty_paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    word_count = sum(len(t.split()) for t in non_empty_paras)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                word_count += len(cell.text.split())

    header_text = []
    for section in doc.sections:
        header_text.extend(p.text.strip() for p in section.header.paragraphs if p.text.strip())

    xml_info = inspect_xml_features(path)
    page_count = None if skip_page_count else measure_page_count(path)
    is_master_cv = "master" in str(path).lower()
    is_us_cv = "3- the us" in str(path).lower()

    errors: list[str] = []
    warnings: list[str] = []

    if is_master_cv:
        errors.append("cv-builder must not write into Master* folders; use master-cv-builder for Master CVs.")
    if page_count is not None:
        if is_us_cv:
            if not (1 <= page_count <= 2):
                errors.append(
                    f"Page count is {page_count}; US CVs require a maximum of 2 pages. "
                    "Adjust selected job experiences or project items instead of shrinking fonts or altering page borders."
                )
        elif not (2 <= page_count <= 3):
            errors.append(
                f"Page count is {page_count}; Brazil/non-US CVs require strictly 2-3 pages. "
                "Adjust selected job experiences or optional highlights/courses instead of shrinking fonts or dropping bullets."
            )
    if xml_info["font_size_violations"]:
        min_pt = 10.0 if is_us_cv else 11.0
        errors.append(
            f"Found {len(xml_info['font_size_violations'])} run(s) smaller than {min_pt:g}pt; never reduce font size."
        )
    max_bullets = 5 if is_us_cv else 4
    for role_info in xml_info["experiences_bullet_counts"]:
        if not (3 <= role_info["bullets"] <= max_bullets):
            errors.append(
                f"Role '{role_info['company']}' has {role_info['bullets']} bullet(s); must keep 3-{max_bullets} bullets per job experience."
            )
    if is_us_cv:
        if not xml_info["us_margins_ok"] or not xml_info["us_border_indents_ok"]:
            errors.append("US CV page margins or negative border indents do not match MultiLang/CVTemplateV2.docx.")
        allowed_us_headings = {"Education", "Experience", "Projects", "Projects and Highlights", "Skills"}
        unexpected_headings = [h for h in xml_info["section_headings"] if h not in allowed_us_headings]
        if unexpected_headings:
            errors.append(f"Unexpected US section heading(s): {unexpected_headings}; must keep exact MultiLang V2 sections.")
    if xml_info["section_separators"] < 4:
        warnings.append(
            f"Only {xml_info['section_separators']} section separator(s) found; ensure separators appear between all sections."
        )
    missing_links = [k for k, ok in xml_info["profile_links_present"].items() if not ok]
    if missing_links:
        errors.append(f"Missing clickable hyperlink(s) for: {', '.join(missing_links)}.")
    if doc.tables:
        warnings.append(f"Document contains {len(doc.tables)} table(s); verify ATS linear order.")
    if header_text:
        errors.append("Document header contains text; contact info must stay in the body.")

    return {
        "file": str(path),
        "bytes": path.stat().st_size,
        "valid": len(errors) == 0,
        "page_count": page_count,
        "word_count": word_count,
        "section_separators": xml_info["section_separators"],
        "section_headings": xml_info["section_headings"],
        "us_margins_ok": xml_info["us_margins_ok"] if is_us_cv else None,
        "us_border_indents_ok": xml_info["us_border_indents_ok"] if is_us_cv else None,
        "profile_links_present": xml_info["profile_links_present"],
        "experiences_bullet_counts": xml_info["experiences_bullet_counts"],
        "font_size_violations": xml_info["font_size_violations"],
        "validation_errors": errors,
        "ats_warnings": warnings,
    }


def cmd_read(args: argparse.Namespace) -> int:
    doc = load_document_or_exit(Path(args.path))
    lines = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip().replace("\n", " ") for cell in row.cells if cell.text.strip()]
            if cells:
                lines.append(" | ".join(cells))
    print("\n".join(lines))
    return 0


def cmd_next_version(args: argparse.Namespace) -> int:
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
    print(
        json.dumps(
            {
                "directory": str(directory),
                "existing_versions": existing,
                "highest_version": highest,
                "next_version": next_num,
                "next_path": str(directory / next_name),
            },
            indent=2,
        )
    )
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    report = build_from_spec(spec, Path(args.output), allow_overwrite=args.allow_overwrite)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["valid"] else 5


def cmd_validate(args: argparse.Namespace) -> int:
    report = validate_cv(Path(args.path), skip_page_count=args.skip_page_count)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["valid"] else 5


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Isolated 2-3 page CV builder and validator.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_read = sub.add_parser("read", help="Read text from a local .docx file.")
    p_read.add_argument("path")
    p_read.set_defaults(func=cmd_read)

    p_next = sub.add_parser("next-version", help="Compute next CV<CandidateName>V<n>.docx path.")
    p_next.add_argument("dir")
    p_next.set_defaults(func=cmd_next_version)

    p_build = sub.add_parser("build", help="Build a 2-3 page .docx CV from a JSON spec.")
    p_build.add_argument("--spec", required=True, help="Path to JSON CV spec.")
    p_build.add_argument("--output", required=True, help="Target CV<CandidateName>V<n>.docx path.")
    p_build.add_argument("--allow-overwrite", action="store_true", help="Only for iterative temp paths, never production CVs.")
    p_build.set_defaults(func=cmd_build)

    p_val = sub.add_parser("validate", help="Validate 2-3 pages, font sizes, 3-4 bullets per role, separators, and hyperlinks.")
    p_val.add_argument("path")
    p_val.add_argument("--skip-page-count", action="store_true")
    p_val.set_defaults(func=cmd_validate)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
