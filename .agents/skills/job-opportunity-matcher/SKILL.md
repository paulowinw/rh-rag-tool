---
name: job-opportunity-matcher
description: >-
  Match job listings against the candidate's resumes and priorities, score fit,
  recommend the right CV folder, and maintain hex-ID CSV trackers in
  `2- Opportunities/<Country>/`. Use when searching, filtering, scoring,
  logging, or looking up job opportunities.
---

# Job Opportunity Matcher & CSV Tracker

Use this skill to evaluate job listings against **the candidate's** target roles, geographies, and resumes, and to manage opportunity CSVs in `2- Opportunities/`.

## Grounding Rules (from AGENTS.md)

1. **Role Priority Order:**
   1. PHP FullStack Senior (English, sponsorship or international USD/EUR)
   2. Tech Lead PHP (Portuguese)
   3. Software Architect PHP + AWS (Portuguese)
   4. Multi-language positions (Big Tech)
   5. Java FullStack Pleno (Portuguese)
   6. Python Pleno (Portuguese)
   - *Deprioritize* legacy/niche/junior/L1–L3 support roles unless explicitly requested.
2. **Active Geographies (Priority Order):** Brazil — São the candidate (Remote > Hybrid > On-site) -> Canada (Sponsorship) -> Australia (Sponsorship) -> US (Sponsorship) -> Europe (Sponsorship).
3. **Contract Rule:** **Never filter out jobs by contract type** (`CLT`, `PJ`, `Contractor` are all accepted).

## Matching & Scoring Workflow

**Default Result Target:** Each job search must deliver **30 unique, active, verified matching job positions** (with direct application URLs, scored and logged in the CSV), unless fewer verified active openings exist after exhaustive multi-source search.

For each candidate job (from web/job-board searches, user-supplied postings, or local files):

1. **Verify Resume Fit:** Check the corresponding regional CV folder in `1- CVs/` (e.g., `1- CVs/2- Brasil/PHPTechLead/`, `1- CVs/2- Brasil/PHPArchitect/`, `1- CVs/3- The US/MasterPHP/`, `1- CVs/3- The US/FullStackPHPJS/`, `1- CVs/1- Irlanda/...`) using `.agents/skills/application-kit-builder/scripts/docx_helper.py` when reading `.docx` contents.
2. **Score Fit (`match_score`, 0–100):**
   - **Core Stack & Role Match (40 pts):** PHP/Laravel/Symfony/JS/TS/AWS or target secondary stack + Senior/Lead/Architect scope.
   - **Geography & Work Model Fit (25 pts):** Remote/SP Hybrid/SP On-site or eligible international sponsorship/remote LATAM.
   - **Architecture & Leadership Signal (20 pts):** Clean/Hexagonal, DDD, Microservices, EDA, squad mentoring, cloud pipelines.
   - **Risk / Exclusion Check (15 pts):** Deduct for hard location blockers (e.g., on-site outside SP without relocation) or strict non-transferable niche mandates.
3. **Assign `target_cv`:** Point to the exact `1- CVs/<Country>/<RoleFolder>/` path that best fits the posting.

## CSV Tracker Standard & Helper Script

Save results inside the matching country folder (`2- Opportunities/2- Brasil/`, `2- Opportunities/3- The US/`, `2- Opportunities/1- Irlanda/`, `2- Opportunities/Portugal/`) using:
`job_positions_<role_slug>_<YYYYMMDD_HHMMSS>.csv`

Required columns: `id,position_name,company_name,link,location,match_score,target_cv,notes`
- `id`: Unique 6-character lowercase hex ID (e.g., `a1b2c3`) so the user can reference any row in future prompts.
- **`link` (Direct Application Links Only — No Generic Links):**
  - **Only add URLs where the candidate can directly view and apply for that specific job posting** (e.g., LinkedIn `/jobs/view/<id>`, Gupy `<company>.gupy.io/job/<token>`, Solides `/vaga/<id>`, Catho `/vagas/<slug>/<id>`, Indeed `/viewjob?jk=<id>`, or direct Greenhouse/Lever/Workday/Ashby/company ATS requisition pages with an active Apply action).
  - **Never add generic links to CSV files.** Reject/exclude company homepages, general `/careers`, `/jobs`, `/vagas`, or `/trabalhe-conosco` landing pages, job-board search result pages (e.g., `linkedin.com/jobs/search`, `indeed.com/jobs?q=...`, `portal.gupy.io/job-search`, category pages without a specific job ID), talent-pool forms without an open role, and expired/closed postings.
  - If a matching job is discovered through a search or careers page, resolve and verify its **direct job application URL** before adding it; if no direct apply link is available, **do not add the row to the CSV**.

Use [csv_tracker.py](./scripts/csv_tracker.py) for deterministic CSV operations:

- **Create a new timestamped CSV:**
  `python3 .agents/skills/job-opportunity-matcher/scripts/csv_tracker.py init --country-dir "2- Opportunities/2- Brasil" --role-slug php_tech_lead`
- **Add or upsert rows from a JSON array** (auto-generates unique 6-char hex IDs and deduplicates by `link`):
  `python3 .agents/skills/job-opportunity-matcher/scripts/csv_tracker.py add --csv "<path>" --json-file "<rows.json>"`
- **Backfill hex IDs onto legacy CSVs** (e.g., existing CSVs missing `id`):
  `python3 .agents/skills/job-opportunity-matcher/scripts/csv_tracker.py backfill --csv "<path>"`
- **Lookup a job by hex `id` or company across `2- Opportunities/`:**
  `python3 .agents/skills/job-opportunity-matcher/scripts/csv_tracker.py find --root "2- Opportunities" --query "a1b2c3"`

## Validation

After updating any CSV, verify row counts and schema with:
`python3 .agents/skills/job-opportunity-matcher/scripts/csv_tracker.py validate --csv "<path>"`
