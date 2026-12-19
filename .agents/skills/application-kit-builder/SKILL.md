---
name: application-kit-builder
description: >-
  Generate position-specific ATS keywords, tailored "About Me" introductions,
  and cover letters for a referenced job (by hex ID, company name, or job
  description). Use whenever preparing application texts in
  `2- Opportunities/<Country>/<Company - Role>/`. For building or tailoring a
  `.docx` CV, use the isolated `cv-builder` skill.
---

# Application Kit Builder (Keywords, Introductions & Cover Letters)

Use this skill to create position-specific written deliverables (`Keywords.md`, `Introduction.md`, and `CoverLetter.md`) inside `2- Opportunities/<Country>/<Company - Role>/` when the user references a job by hex `id`, company name, or pasted job description.

> [!NOTE]
> Tailored `.docx` CV generation is handled separately by the isolated `cv-builder` skill.

## Step 1: Resolve Target Job & Ground Truth

1. If given a hex `id` or company name, locate the job via:
   `python3 .agents/skills/job-opportunity-matcher/scripts/csv_tracker.py find --root "2- Opportunities" --query "<id_or_company>"`
2. Determine **Target Language** from the country/job posting:
   - Brazil -> **PT-BR** (unless job posting is in English), referencing `1- CVs/2- Brasil/` (gold-standard refs: `CV/CVMasterV1.docx`, `PHPTechLead/CVMasterV1.docx`, `PHPArchitectFull/CVMultiLangV2.docx`).
   - US/Canada/Australia/Remote USD -> **English**, referencing `1- CVs/CV/CVMasterV1.docx` as the verified experience dictionary and `1- CVs/3- The US/MultiLang/CVTemplateV2.docx` as the exclusive US layout template (max 2 pages).
   - Ireland/Europe -> **English**, referencing `1- CVs/1- Irlanda/`.
   - Portugal -> **PT or EN** per posting, referencing `1- CVs/Portugal/`.
3. **Consult the Regional Master CV Dictionary First:** Read `1- CVs/<Country>/Master<Specialization>/` (or `MasterSoftwareEngineer`, `MasterTechLead`, `MasterSoftwareArchitect`) and relevant `My STAR cases/` files using [docx_helper.py](./scripts/docx_helper.py) to verify employers, dates, metrics, and STAR-backed evidence:
   `python3 .agents/skills/application-kit-builder/scripts/docx_helper.py read "<path/to/file.docx>"`
   - **Important:** If `docx_helper.py` reports a `0-byte` cloud-only file, stop and tell the user which file needs to be exported/synced locally before proceeding.

## Step 2: Generate the Application Kit Deliverables

Create/update `2- Opportunities/<Country>/<Company - Role>/` with the templates in [references/kit-templates.md](./references/kit-templates.md):

1. **`Keywords.md`** *(Always generate in full detail)*
   - Extract and group every keyword from the job description into:
     1. **Must-Have Technical & Stack Keywords**
     2. **Architecture, Cloud & Quality Keywords**
     3. **Leadership, Process & Delivery Keywords**
     4. **Domain & Business Keywords**
   - For each keyword, provide: **JD Exact Phrase** | **the candidate's Verified Evidence (Company/Project)** | **Status (`Exact Match` / `Adjacent` / `Gap`)** | **Where to Inject (Summary / Experience Bullet / Skills)**.
2. **`Introduction.md`** *(Position-specific "About Me" in the job's language)*
   - **30-Second Elevator Pitch** (~75–90 words): Hook tailored to this exact role's core pain point + 17+ years + top relevant stack/leadership proof.
   - **2-Minute Spoken/Written Introduction** (~220–280 words): Structured as *Present Scope -> Relevant Peak Achievements (2–3 verified projects/metrics) -> Why This Company & Role*.
   - **LinkedIn / Recruiter DM Opener** (3–4 lines ready to paste).
3. **`CoverLetter.md`** *(In the job's language)*
   - Concise (3–4 short paragraphs), mapping the candidate's verified outcomes directly to the job's stated priorities—never generic boilerplate.

If a tailored `.docx` CV is also needed for the role, hand off CV creation to the **`cv-builder`** skill.

## Step 3: Quality Gate & Optional HR Manager Audit

- Verify every company name, date, metric, and technology against populated files on disk.
- Verify the target language matches the job posting (while keeping your chat summary to the candidate in English).
- For high-priority roles, invite or invoke `hr-manager` to score the resulting kit against `cv-ats-auditor/references/scoring-rubric.md`.
