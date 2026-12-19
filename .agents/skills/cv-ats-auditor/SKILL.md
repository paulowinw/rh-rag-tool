---
name: cv-ats-auditor
description: >-
  Audit a `.docx` CV, cover letter, or LinkedIn profile for ATS parseability,
  keyword coverage, quantified impact, seniority calibration, and red flags.
  Use when asked to review, score, or critique a resume or profile.
---

# CV & LinkedIn ATS Auditor

Use this skill to perform a rigorous ATS and recruiter audit on any CV in `1- CVs/` or LinkedIn profile text, optionally paired against a target job description.

## Audit Workflow

1. **Extract Target File Safely:**
   - For `.docx` files, run:
     `python3 .agents/skills/application-kit-builder/scripts/docx_helper.py read "<path/to/CV.docx>"`
   - Also inspect `.docx` structural ATS risks (tables, headers/footers, columns, image count):
     `python3 .agents/skills/application-kit-builder/scripts/docx_helper.py inspect-ats "<path/to/CV.docx>"`
   - If the file is 0 bytes (Google Drive cloud-only), stop and report it immediately.
2. **Check Workspace Compliance (`AGENTS.md`):**
   - Regional template isolation (correct country folder and language: PT-BR for Brazil, EN for US/IE/CA/AU/international).
   - Strict `CV<CandidateName>V<n>.docx` versioning inside a dedicated purpose folder.
   - **Section Line Separators:** Verify horizontal line separators are present between every CV section/sector.
   - **Clickable Profile Hyperlinks:** Verify **LinkedIn** (`https://www.linkedin.com/in/<your-profile>/`), **Website** (`https://your-website.example.com`), and **GitHub** (`https://github.com/<your-username>`) are included as real clickable `.docx` hyperlinks (not plain text).
   - **Regional Page Standard (Except Master CVs):** Brazil and non-US non-master CVs must be **2–3 pages**; **US non-master CVs (`1- CVs/3- The US/`) must be a maximum of 2 pages** (using the `1- CVs/3- The US/MultiLang/CVTemplateV2.docx` template, exact sections with `Project` optionally `Projects and Highlights`, preserved font sizes/configs, and page borders); only Master CVs (`Master*`) may exceed the page cap.
   - **Master CV Dictionary Alignment:** Cross-check dates, employer names, metrics, and technical claims in tailored CVs against the matching regional Master CV (`1- CVs/<Country>/Master*/`), plus gold-standard references (`1- CVs/CV/CVMasterV1.docx`, `1- CVs/CV/CVMasterV1.docx`) and external thought leadership (`your-website.example.com`, LinkedIn, GitHub).
3. **Run 5-Point ATS & Recruiter Inspection:**
   - **ATS Parsing Safety:** Contact info in body (not hidden in headers/footers), standard section headings, minimal multi-column tables/textboxes, consistent date formats (`MM/YYYY`).
   - **Keyword & Domain Coverage:** Exact-match terms from target JD (or target role archetype) present in **Headline/Summary + Recent Experience**, not only a bottom tag list.
   - **Bullet Quality (Action + Tech + Impact):** Flag passive/generic bullets and propose concrete rewrites grounded strictly in verified workspace facts.
   - **Seniority Calibration:** Check whether the CV clearly signals Senior IC vs. Tech Lead vs. Software Architect without mixed signals.
   - **Chronology & Red Flags:** Check overlapping dates, title inflation/deflation, and language consistency.
4. **Score & Report:**
   - Apply the 100-point rubric in [references/scoring-rubric.md](./references/scoring-rubric.md).
   - Output: **Verdict + Score**, **Top 5 Blockers (fix first)**, **Section-by-Section Line Edits**, and **ATS Parsing Warnings**.
   - Do not build or rewrite `.docx` CVs inside this audit skill—if a rebuilt or improved non-master CV is needed, delegate to the **`cv-builder`** skill (or **`master-cv-builder`** for Master CVs).
