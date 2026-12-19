# AGENTS.md — Career, Resume & Job Search Workspace Guide

This workspace helps **<YOUR_FULL_NAME>** organize resumes, job searches, application kits, and interview preparation using AI agents and reusable skills.

> [!IMPORTANT]
> Replace all `<PLACEHOLDER>` values in this file and customize `1- CVs/CV/CVMasterV1.docx` with your real career history before generating tailored resumes or applications.

---

## 1. Candidate Profile & External Sources

- **Name:** `<YOUR_FULL_NAME>`
- **Primary Identity:** `<YOUR_PRIMARY_IDENTITY>` (e.g., Software Engineer, Tech Lead, Software Architect)
- **Years of Experience:** `<X+ years>`
- **Core Languages & Ecosystems:**
  - **Primary:** `<PRIMARY_STACK>` (e.g., PHP / Laravel / Symfony, JavaScript / TypeScript / Node.js / React)
  - **Secondary:** `<SECONDARY_STACK>` (e.g., Java, Python, C#)
  - **Architecture, Cloud & Data:** `<CLOUD_AND_ARCHITECTURE_SKILLS>`
- **External Sources (consult when writing or optimizing resumes):**
  - Email: `<YOUR_EMAIL>`
  - LinkedIn: `<YOUR_LINKEDIN_URL>`
  - Portfolio / Blog: `<YOUR_WEBSITE_URL>`
  - GitHub: `<YOUR_GITHUB_URL>`

---

## 2. Communication & Language Rules

- **User Interaction:** Always respond to the user in **English** (or change this to your preferred chat language).
- **Generated Deliverables:** Write resumes, cover letters, introductions, keywords, and interview prep materials in the **language required by the target country folder or job posting** (e.g., PT-BR for Brazil, English for US/Ireland/Canada/Australia/international remote, PT or EN for Portugal).

---

## 3. Target Role & Geographic Priorities

### Role Priority Order
1. `<PRIORITY_ROLE_1>` (e.g., Tech Lead — Portuguese / Remote)
2. `<PRIORITY_ROLE_2>` (e.g., Senior Full-Stack Engineer — English / USD or EUR)
3. `<PRIORITY_ROLE_3>` (e.g., Software Architect)
4. `<PRIORITY_ROLE_4>` (Optional secondary stack)

*Do not prioritize legacy/niche/junior/non-target roles unless explicitly requested.*

### Active Geographies (Priority Order)
1. `<PRIMARY_LOCATION_REMOTE>` (e.g., Brazil — São Paulo Remote)
2. `<PRIMARY_LOCATION_HYBRID>` (e.g., Brazil — São Paulo Hybrid)
3. `<PRIMARY_LOCATION_ONSITE>` (e.g., Brazil — São Paulo On-site)
4. `<INTERNATIONAL_TARGETS>` (e.g., Remote International / Sponsorship countries)

### Work & Contract Preferences
- Accepted models: **CLT**, **PJ**, **Contractor** (adjust as needed).
- **Never filter out jobs by contract type** during searches or matching unless explicitly instructed.

---

## 4. Workspace Structure & Strict Versioning Rules

### Directory Map
- `1- CVs/` — Resume folders. Starts with `1- CVs/CV/CVMasterV1.docx` (a Brazilian-style Master CV template populated with fictitious sample data). Create dedicated role/country folders as you expand (e.g., `1- CVs/2- Brasil/TechLead/`).
- `2- Opportunities/` — Job search CSV trackers and company application folders (`2- Opportunities/<Country>/<Company - Role>/`).
- `My STAR cases/` — Verified STAR behavioral and architectural case studies (`.md` or `.docx`).
- `.agents/agents/` — `hr-consultant` (tactical per-job deliverables) and `hr-manager` (strict ATS gatekeeper & career coach).
- `.agents/skills/` — Reusable workflows for Master CV creation, tailored CV building, ATS audits, job matching, application kits, interview prep, compensation comparison, and opening CSV links in Chrome.

### Strict CV Versioning Rule (NEVER OVERWRITE)
- **Never overwrite an existing CV file** for the same purpose.
- Keep each CV purpose in its own dedicated folder with versioned files inside:
  - Example: `CV/CVMasterV1.docx`, `CV/CVMasterV2.docx`, or `TechLead/CV<CandidateName>V1.docx`
- Always check the highest existing `V<n>` in the target folder and increment by 1 before saving a new `.docx`.

### Regional Templates & Master Resumes
- **Brazil Standard Template (Included):** `1- CVs/CV/CVMasterV1.docx` uses the Brazil A4 format (`Montserrat 11pt` body/bullets, `Arial 18pt` section headings, `#A0A0A0` horizontal section separators, real clickable hyperlinks in body, zero tables, zero header text).
  - Non-master Brazil CVs: **2–3 pages**.
  - Master CVs (`*Master*`): **exempt from page limits** — keep complete career history as your canonical experience dictionary.
- **Other Regions (Optional):** When targeting US/Canada/Australia/Europe, create a separate regional template folder and keep its formatting isolated from Brazil.
- **Note on 0-byte cloud-only files:** Some cloud-synced folders (Google Drive, OneDrive) store stubs as `0` bytes locally. Always read populated files on disk and notify the user if a file needs to be exported/synced locally.

---

## 5. Resume Optimization Guidelines

1. **Always verify facts locally:** Ground every company, date, metric, and technology in populated CVs, `My STAR cases/`, or user-provided documents. **Never invent metrics, employers, or skills.**
2. **Tailor without bloating:** Emphasize the target stack and role scope (IC delivery for Software Engineer; squad leadership, Agile, mentoring, and quality governance for Tech Lead; system boundaries, cloud, DDD, patterns, FinOps, and cross-team ADRs for Software Architect).
3. **Formatting, Hyperlinks & Page Limit:** Always include horizontal line separators between CV sections, real clickable hyperlinks for **Email**, **LinkedIn**, **Website**, and **GitHub** (in the document body, never headers/footers), and respect regional page limits (**2–3 pages** for non-master Brazil CVs; **max 2 pages** for US CVs; unlimited for Master CVs).

---

## 6. Job Search & Application Workflow

### Searching & Tracking (`2- Opportunities/`)
- Match and search jobs **according to your Master/tailored resumes**.
- **Target 30 Results per Job Search:** Whenever conducting a job search, aim to log **30 unique, active, matching job positions** per search with verified direct application URLs.
- Save search results inside `2- Opportunities/<Country>/` (or `2- Opportunities/`) using:
  - `job_positions_<role_slug>_<YYYYMMDD_HHMMSS>.csv`
- **Required CSV columns:**
  - `id`: Short unique 6-char **hexadecimal ID** (e.g., `a1b2c3`) to reference any row in prompts.
  - `position_name`, `company_name`, `link`, `location`, `match_score`, `target_cv`, `notes`.
  - **Direct Application Links Only (`link`):** Never add generic homepages, `/careers` landing pages, search result pages, or general talent pools.
- **Opening Links in Google Chrome (Confirmation Required):** Always ask the user for confirmation before launching Google Chrome to open CSV links.

### Preparing for a Referenced Job
When the user references a job (by hex `id`, company name, or job description), create or update `2- Opportunities/<Country>/<Company - Role>/` with:
1. **`Keywords.md`:** ATS and domain keywords mapped against verified experience.
2. **`Introduction.md`:** Tailored "About Me" intros (30s pitch, 2-min intro, recruiter DM).
3. **`CoverLetter.md`:** Tailored cover letter connecting measurable outcomes to the company's needs.
4. **Tailored CV (if requested):** New versioned `.docx` (`CV<CandidateName>V<n>.docx`).
5. **`InterviewPrep.md`:** Mapped STAR cases from `My STAR cases/`, likely technical/architectural questions, and strategic talking points.

---

## 7. Career Coaching & Progression Strategy

- **Immediate Priority:** `<YOUR_SHORT_TERM_GOAL>`
- **Medium/Long-Term Trajectory:** `<YOUR_LONG_TERM_GOAL>` (e.g., Senior -> Tech Lead -> Software Architect -> Staff / CTO)
- **Coaching Focus:** Map advice directly to verified strengths and highlight high-leverage next steps toward your target level.
