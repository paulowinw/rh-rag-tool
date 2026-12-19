---
name: cv-builder
description: >-
  Build, tailor, and update non-master `.docx` CVs (`CV<CandidateName>V<n>.docx`)
  from Master CV dictionaries without reducing font sizes or bullets per job
  experience (2–3 pages for Brazil; maximum 2 pages for The US using the
  `MultiLang/CVTemplateV2.docx` template). Use when asked to create, tailor,
  or update a role-specific or job-specific CV in `1- CVs/<Country>/` or
  `2- Opportunities/<Country>/`.
---

# CV Builder (Regional Tailored & Role-Specific CVs)

Use this isolated skill whenever creating, tailoring, or updating a non-master `.docx` CV (`CV<CandidateName>V<n>.docx`) for **<YOUR_FULL_NAME>**.

> [!IMPORTANT]
> This skill builds **non-master CVs** only (2–3 pages for Brazil; max 2 pages for The US). Do **not** use it for exhaustive Master CVs (`Master*`); Master CVs belong strictly to `master-cv-builder`.

---

## Core Non-Negotiable Rules

1. **Regional Page Limits:**
   - **Brazil (`1- CVs/2- Brasil/` and Brazil opportunities):** Strictly **2 or 3 pages** (`2 <= pages <= 3`, never 1 page, never 4+ pages).
   - **The US (`1- CVs/3- The US/` and US/Canada/Australia/Remote USD opportunities):** **Maximum of 2 pages** (`1 <= pages <= 2`, target 2 pages, never 3+ pages).
2. **NEVER Reduce Font Sizes:**
   - **Brazil:** Keep body/bullets at `11pt` (`Montserrat`), section headings at `18pt` (`Arial`), candidate name at `18pt` (`Montserrat`).
   - **The US:** Keep `Arial` with exact template sizes (`17pt` candidate name, `15pt` section headings, `10pt` body/bullets/role headers/skills/links) and exact `1.15` line spacing and page borders/indents.
3. **Select Only the Most Relevant Job Experiences (Instead of Cramming All Roles):**
   - When a CV exceeds its regional page limit, **drop older or less-relevant job experiences** rather than shrinking fonts or stripping bullets. Pick only the **most relevant job experiences** for the requested CV / target job description (typically 3–5 roles for Brazil; 3–4 roles for The US).
   - If a Brazil CV is under 2 pages, add the next most relevant verified job experience (with 3–4 bullets) or relevant highlights/courses from the Master CV.
4. **Keep Rich Bullets Per Included Job Experience:**
   - **Brazil:** Keep **3 to 4 rich, self-contained bullet points** (`Bold Lead-in: Action + Scope + Exact Tech Stack + Patterns + Quantified Result`) per included role.
   - **The US (`MultiLang/CVTemplateV2.docx` structure):** Keep **3 to 5 bullets** per included role: 2–4 concise achievement bullets followed by the underlined `Leveraged knowledge in ...` tech-stack bullet, matching the template format.
5. **Regional Template Fidelity (`MasterPHPTechLead` for Brazil, `MultiLang/CVTemplateV2.docx` for The US):**
   - **Brazil (`1- CVs/2- Brasil/` or Brazil opportunities):** Keep current rules unchanged—clone the exact template, fonts, spacing, margins, section separators, and hyperlink styling of `1- CVs/CV/CVMasterV1.docx` (PT-BR unless the job posting requires English). See [references/template-specs.md](./references/template-specs.md).
   - **The US (`1- CVs/3- The US/` and US/Canada/Australia/Remote USD):** English only. Always clone `1- CVs/3- The US/MultiLang/CVTemplateV2.docx` **exclusively** as the template—never substitute any other template. Keep the exact same sections (**Header**, **Education**, **Experience**, **Projects** or **Projects and Highlights**, **Skills** — no extra Summary or Courses sections), exact `Arial` font sizes (`17pt`/`15pt`/`10pt`), `1.15` line spacing, horizontal section separators, clickable hyperlinks, and exact page borders (`0.20"` top/bottom, `1.00"` section left/right with `-1260` twips paragraph indents giving `0.125"` effective borders).
   - **Other Countries (`AGENTS.md` regional isolation):**
     - `1- CVs/1- Irlanda/` (Ireland/Europe): English, matching populated regional template.
     - `1- CVs/Portugal/`: PT (`Português/`) or EN (`Inglês/`), matching regional template.
6. **Mandatory ATS & Formatting Elements (`AGENTS.md`):**
   - **Horizontal Section Separators** between every major CV section (`Header`, `Summary`, `Education`, `Experience`, `Highlights`, `Skills/Courses`).
   - **Real Clickable Hyperlinks** in the document body for **Email** (`mailto:<YOUR_EMAIL>`), **LinkedIn** (`https://www.linkedin.com/in/<your-profile>/`), **Website / Blog** (`https://your-website.example.com`), and **GitHub** (`https://github.com/<your-username>`).
   - **Contact Info in Body Only** (never inside Word headers/footers) and **no multi-column layout tables**.
7. **Strict Versioning (NEVER OVERWRITE):**
   - Always check the highest `V<n>` in the target directory first and save as `CV<CandidateName>V<n+1>.docx`:
     `python3 .agents/skills/cv-builder/scripts/cv_builder.py next-version "<target_cv_dir>"`

---

## Workflow

### Step 1: Ground Truth & Experience Selection
1. Read the target job description or requested role archetype (e.g., `PHPTechLead`, `PHPArchitectFull`, `FullStackPHPJS`, or a specific company in `2- Opportunities/`).
2. Read the matching **Master CV Dictionary** first (`1- CVs/CV/CVMasterV1.docx` for Brazil, `1- CVs/CV/CVMasterV1.docx` as fact dictionary for The US, or the corresponding `1- CVs/<Country>/Master*/CVMasterV1.docx`) using:
   `python3 .agents/skills/cv-builder/scripts/cv_builder.py read "<path/to/MasterCV.docx>"`
   - Also inspect relevant `My STAR cases/` and external thought leadership (`https://your-website.example.com`, LinkedIn, GitHub) when needed.
   - **0-Byte Guard:** If any source `.docx` is 0 bytes (Google Drive cloud-only), stop and report it to the candidate immediately—never invent missing details.
3. Apply [references/selection-rules.md](./references/selection-rules.md) to select content matching the regional template sections:
   - **Brazil (`MasterPHPTechLead` template, 2–3 pages):** `RESUMO PROFISSIONAL` (1–2 concise paragraphs), `FORMAÇÃO ACADÊMICA`, `EXPERIÊNCIA PROFISSIONAL` (top 3–5 roles with 3–4 bullets each), and optional `DESTAQUES`, `COMPETÊNCIAS TÉCNICAS E DE LIDERANÇA`, `CURSOS E CERTIFICAÇÕES`.
   - **The US (`MultiLang/CVTemplateV2.docx` template, max 2 pages):** Keep the exact template sections only: **Header** (Name + clickable links), **Education**, **Experience** (top 3–4 roles, each with 2–4 concise achievement bullets + `Leveraged knowledge in ...`), **Projects** or **Projects and Highlights**, and **Skills**. Do **not** add a Summary or Courses section.

### Step 2: Build `.docx` Using the Regional Template
1. Determine next version path with `next-version`:
   `python3 .agents/skills/cv-builder/scripts/cv_builder.py next-version "<target_dir>"`
2. For **Brazil (`1- CVs/2- Brasil/` and Brazil job packs)**, build directly from the `MasterPHPTechLead` template using [cv_builder.py](./scripts/cv_builder.py):
   - Prepare a structured JSON spec (see [references/template-specs.md](./references/template-specs.md)) and run:
     `python3 .agents/skills/cv-builder/scripts/cv_builder.py build --spec "<spec.json>" --output "<target_dir>/CV<CandidateName>V<n>.docx"`
   - This clones `1- CVs/CV/CVMasterV1.docx`'s styles, embedded `Montserrat` font, `Arial 18pt` section headings, `Montserrat 11pt` body/bullets, `numId=1` bullets, `#A0A0A0` horizontal section separators, A4 page geometry, and clickable hyperlinks.
3. For **The US (`1- CVs/3- The US/` and US/Canada/Australia/Remote USD packs)**, build from `1- CVs/3- The US/MultiLang/CVTemplateV2.docx` using `cv_builder.py build` (with `"template": "1- CVs/3- The US/MultiLang/CVTemplateV2.docx"` and `"style_preset": "us_multilang_v2"`), preserving its exact US Letter geometry, `0.20"` top/bottom & `-1260` twips paragraph page borders, `Arial` `17pt`/`15pt`/`10pt` typography, `1.15` line spacing, horizontal separators, clickable hyperlinks, exact sections (`Projects` or `Projects and Highlights`), and **maximum 2 pages**.
4. For **Irlanda / Portugal**, clone that country folder's populated `.docx` template while enforcing its regional page, font-size, bullet, separator, and hyperlink rules.

### Step 3: Validate Page Count, Font Sizes, Bullet Counts & ATS Compliance
Run the built-in validator on the generated `.docx`:
`python3 .agents/skills/cv-builder/scripts/cv_builder.py validate "<target_dir>/CV<CandidateName>V<n>.docx"`

Verify **all** checks pass:
- `page_count` is **`2` or `3`** for Brazil (or **`<= 2`** for The US), rendered via LibreOffice + `pdfinfo`.
- `experiences_bullet_counts`: Every included job experience has **3 or 4 bullets** (Brazil) or **3–5 bullets** including `Leveraged knowledge` (US).
- `font_size_violations`: Empty (no body/bullet text shrunk below `11pt` on Brazil or `10pt` on US).
- `section_separators >= 4` (Brazil) or `>= 3` (US: Header/Education, Education/Experience, Experience/Projects, Projects/Skills).
- `profile_links_present`: `linkedin: true`, `website: true`, `github: true` (plus `mailto:` email link).
- `tables == 0`, `has_header_text == false`.

If `page_count` exceeds the regional maximum (`> 3` for Brazil, `> 2` for The US), **remove the least relevant job experience** (or trim optional items in `Projects and Highlights` / `DESTAQUES`) from the spec and re-run `build` + `validate`—**never** shrink font sizes, change page borders, or drop bullets below minimum.
If a Brazil CV has `page_count < 2`, **add the next most relevant job experience** (with 3–4 bullets) or relevant highlights/courses and re-run `build` + `validate`.

### Step 4: Report to the candidate (in English)
Provide:
- Clickable `file://` link to the new `CV<CandidateName>V<n>.docx`
- Exact `page_count`, `word_count`, and validation results
- List of selected job experiences (and bullet counts per role) explaining why they were prioritized for this target CV
- Any `0`-byte cloud-only files encountered (if any)
