---
name: master-cv-builder
description: >-
  Build and update exhaustive, specialization-customized Master CVs
  (`CV<CandidateName>V<n>.docx`) that aggregate every verified career experience,
  STAR case, metric, technology, and course found across the workspace. Master
  CVs serve as the canonical dictionary for all downstream tailored CVs. Use when
  asked to create, rebuild, expand, or specialize a Master CV (e.g.,
  MasterPHPTechLead, MasterSoftwareArchitect, MasterSoftwareEngineer,
  MasterTechLead).
---

# Master CV Builder (Canonical Experience Dictionary)

Use this skill to create or update **Master CVs** for **<YOUR_FULL_NAME>** inside `1- CVs/<Country>/Master<Specialization>/CV<CandidateName>V<n>.docx`.

A **Master CV** has three defining rules:
1. **Exhaustive Coverage:** It MUST include **every single career experience, project, certification/course, and verified detail** found across all populated files in the workspace (`1- CVs/`, `My STAR cases/`, root documents, `olds and diverses/`). Never drop older or non-primary-stack roles.
2. **Specialization-Customized Framing:** Every experience's title/framing, job activities (`Atividades` / bullets), Professional Summary, Highlights (`DESTAQUES`), and skills must be rewritten and prioritized for the target specialization (e.g., `MasterPHPTechLead` focuses every role's activities on leadership and PHP, while preserving full factual accuracy).
3. **Dictionary for Other CVs:** Master CVs are exempt from the 3-page limit and serve as the **single source of truth / dictionary** from which `application-kit-builder` and `cv-ats-auditor` extract and condense bullets when producing `<= 3`-page role- or job-specific CVs.

---

## Step 1: Resolve Target Country, Folder, Template & Version

1. **Country, Language & Regional Template:**
   - **Brazil (`1- CVs/2- Brasil/`):** Language **PT-BR** (unless explicitly requested in EN). Reference styling/structure from `1- CVs/2- Brasil/PHPArchitectFull/CVMultiLangV2.docx` and `1- CVs/CV/CVMasterV1.docx`.
   - **The US (`1- CVs/3- The US/`):** Language **English**. Use `1- CVs/CV/CVMasterV1.docx` as the canonical Master PHP experience dictionary (for non-master US CVs, `cv-builder` uses `1- CVs/3- The US/MultiLang/CVTemplateV2.docx` exclusively as the layout template with a 2-page maximum).
   - **Irlanda (`1- CVs/1- Irlanda/`):** Language **English**. Inspect populated templates under `1- CVs/1- Irlanda/` matching the requested template style.
   - **Portugal (`1- CVs/Portugal/`):** Language **PT** (`Português/`) or **EN** (`Inglês/`).
2. **Master Folder Naming (`*Master*`):**
   - Always name the destination folder with the `Master` prefix so `docx_helper.py` (`is_master_cv`) recognizes it and exempts it from the 3-page cap:
     - Core archetypes (`AGENTS.md`): `MasterSoftwareEngineer`, `MasterTechLead`, `MasterSoftwareArchitect`
     - Stack-specific specializations: `MasterPHPTechLead`, `MasterPHPArchitect`, `MasterPHPFullStack`, `MasterJavaFullStack`, `MasterPython`, `MasterMultiLang`, etc.
3. **Strict Versioning (NEVER OVERWRITE):**
   - Always check the next safe version before writing:
     `python3 .agents/skills/application-kit-builder/scripts/docx_helper.py next-version "<1- CVs/<Country>/Master<Specialization>>"`
   - Save the output strictly as `CV<CandidateName>V<n>.docx`.

---

## Step 2: Mine ALL Experiences & Details Across the Workspace

Never rely on a single CV as your source. Run [workspace_miner.py](./scripts/workspace_miner.py) to harvest every populated source across the workspace:

1. **Inventory populated vs. 0-byte cloud-only files:**
   `python3 .agents/skills/master-cv-builder/scripts/workspace_miner.py inventory`
   *(Defaults to `--scope core` for speed across root, `My STAR cases/`, Brazil, and US; pass `--scope all` to include Irlanda/Portugal and `--include-olds` to include `olds and diverses/` and `1- CVs/Olds/`.)*
   - **Cloud-only rule:** Never guess contents of `0`-byte Google Drive stubs; note them in your final report if they look relevant so the candidate can export/sync them if desired.
2. **Extract all unique experiences, STAR details, and courses:**
   `python3 .agents/skills/master-cv-builder/scripts/workspace_miner.py extract-all --output "/tmp/master_workspace_dump.md"` *(or inspect directly via stdout / targeted search)*
   - Always include:
     - Root documents (e.g., your own experience notes or introduction documents)
     - All populated files in `My STAR cases/` (capture every technical detail, system name, pattern, latency/throughput metric, incident count, team size, and business impact)
     - Populated CVs across `1- CVs/2- Brasil/` (including `PHPTechLead`, `PHPArchitectFull`, `PHP`, `JavaPythonTechLead`, `MultiLangDevOpsAI`, `NodeJavaLider`, `CSharp...`, etc.), `1- CVs/3- The US/`, `1- CVs/1- Irlanda/`, `1- CVs/Portugal/`, and `olds and diverses/`
     - External thought leadership (`AGENTS.md`): `https://your-website.example.com`, `https://your-website.example.com/blog`, `https://www.linkedin.com/in/<your-profile>/`, `https://github.com/<your-username>`.
3. **Search specific companies or topics when enriching bullets:**
   `python3 .agents/skills/master-cv-builder/scripts/workspace_miner.py search --query "<company_or_tech>"`
4. **Reconcile Facts & Dates:**
   - Ensure **every employer/experience** discovered in the workspace appears in reverse chronological order.
   - If two workspace files disagree on dates or scope (e.g., overlapping periods or slightly different month ranges), cross-check against the gold-standard Brazil CVs (`PHPArchitectFull/CVMultiLangV2.docx`, `PHPTechLead/CVMasterV1.docx`) and STAR cases, keep the most consistent verified timeline, and report any unresolved discrepancy to the user.

---

## Step 3: Customize Every Experience for the Target Specialization

Read [references/specialization-lenses.md](./references/specialization-lenses.md) and apply the matching specialization lens to **every** section of the Master CV:

1. **Summary (`RESUMO PROFISSIONAL` / `PROFESSIONAL SUMMARY`):**
   - Anchor identity immediately in the specialization (e.g., *Tech Lead PHP*, *Arquiteto de Software PHP + AWS*, *Senior PHP Full-Stack Engineer*).
   - Synthesize full career depth, core specialization pillars, signature projects, and exhaustive specialization-relevant keywords.
2. **All Experiences — Customized Activities (Never Drop an Employer):**
   - Include **100% of experiences** found in the workspace.
   - For **every** experience, customize the `Atividades` / bullet points toward the Master CV's specialization with maximum verified detail:
     - **Direct-match roles** (e.g., PHP / Tech Lead roles for `MasterPHPTechLead`): Expand with full architectural, leadership, squad governance, mentoring, code review, PHP internals/frameworks, testing, CI/CD, and quantified outcome details from CVs + STAR cases.
     - **Adjacent / other-stack roles** (e.g., adjacent-stack or teaching roles): Keep full factual accuracy (never invent PHP where it wasn't used), and highlight **transferable specialization activities** first—such as leadership, squad mentoring, architecture/design patterns (GoF/GRASP/SOLID), cross-system integration/interoperability with PHP/APIs, process/Fast Track delivery, and technical governance.
3. **Highlights (`DESTAQUES` / `KEY ACCOMPLISHMENTS`) & Courses (`CURSOS`):**
   - Frame top highlights around the specialization's highest-impact proof points.
   - Include the **complete** verified list of courses, certifications, degrees, and languages found across the workspace.

---

## Step 4: Structure as the Canonical Dictionary for Other CVs

Follow [references/dictionary-protocol.md](./references/dictionary-protocol.md) so downstream skills can extract cleanly from this Master CV:

- Write **self-contained, modular, information-dense bullets** (`Action + Scope/Leadership + Exact Tech Stack + Patterns/Architecture + Quantified Result`).
- Put **explicit stack tags and concrete metrics** inside each role's activities rather than hiding them only in a bottom keyword dump.
- Keep section headings, company headers (`Company | Domain | Location`), role lines (`Cargo:` / Title), and date formats (`MM/YYYY - MM/YYYY`) uniform throughout the document.
- Do **not** artificially truncate or drop details to chase a 3-page limit—Master CVs are intentionally comprehensive (`5–10+` pages as needed) so every future 2–3 page tailored CV can pull directly from them.

---

## Step 5: Build `.docx`, Enforce Formatting Rules & Validate

When generating the `.docx` (cloning the regional template's paragraph/run styles and fonts):

1. **Mandatory Formatting (`AGENTS.md`):**
   - **Horizontal Section Separators:** Add a horizontal rule separator (`add_section_separator` from `.agents/skills/application-kit-builder/scripts/docx_helper.py`) between every major CV section (`Header`, `Summary`, `Education`, `Experience`, `Highlights`, `Courses/Skills`).
   - **Clickable Profile Hyperlinks:** Embed real clickable `.docx` hyperlinks (`add_hyperlink`) for all three profiles:
     - LinkedIn: `https://www.linkedin.com/in/<your-profile>/`
     - Website/Blog: `https://your-website.example.com`
     - GitHub: `https://github.com/<your-username>`
   - **ATS Body Placement:** Keep all contact info and links in the document body (not inside headers/footers) and avoid multi-column layout tables.
2. **Validate Coverage & ATS Compliance:**
   - Run ATS & structure inspection:
     `python3 .agents/skills/application-kit-builder/scripts/docx_helper.py inspect-ats "<path/to/CV<CandidateName>V<n>.docx>"`
   - Run Master CV employer coverage check:
     `python3 .agents/skills/master-cv-builder/scripts/workspace_miner.py coverage --cv "<path/to/CV<CandidateName>V<n>.docx>"`
   - Confirm:
     - `is_master_cv: true`
     - `profile_links_present`: `linkedin: true`, `website: true`, `github: true`
     - `section_separators >= 4`
     - Every known employer from the workspace is present in the output CV.
3. **Report to the candidate (in English):**
   - Provide clickable file path to the new `CV<CandidateName>V<n>.docx`, page count, word count, list of all included experiences, any date/fact discrepancies reconciled, and any `0`-byte cloud-only files that could not be read.
