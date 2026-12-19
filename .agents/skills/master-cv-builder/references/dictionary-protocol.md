# Master CV Dictionary Protocol

A **Master CV** is not just a long resume—it is the **canonical dictionary of verified career facts** for its target country, language, and specialization. All tailored CVs (`<= 3` pages) and application kits derive from it.

---

## 1. Why Master CVs Are the Dictionary

- **Zero Information Loss:** Tailored CVs must fit `<= 3` pages, which forces condensing older roles or cutting secondary bullets. The Master CV preserves *everything* found in the workspace (every employer, project, STAR metric, architecture pattern, tool, course, and language) in one authoritative `.docx`.
- **Single Source of Truth:** When `application-kit-builder` prepares a CV for a job opening in `2- Opportunities/<Country>/<Company - Role>/`, it reads the matching Master CV first (e.g., `1- CVs/CV/CVMasterV1.docx`) instead of piecing together scattered drafts or inventing bullets.
- **Consistency Across Versions:** Dates, employer names, titles, metrics, and technical terminology stay consistent across every downstream CV, cover letter, introduction, and interview prep doc.

---

## 2. How to Write Master CV Entries So They Work as a Dictionary

1. **Self-Contained Bullets:** Each bullet under `Atividades` / Experience should stand on its own without depending on surrounding bullets. Include:
   - **Action / Ownership** (e.g., *Liderou*, *Arquitetou*, *Implementou*, *Mentorou*)
   - **System / Business Context** (e.g., *plataforma MoneyTime com 1M+ downloads*, *e-commerce Black Friday*)
   - **Exact Technologies & Patterns** (e.g., *PHP 8.x, Laravel, Clean Architecture, Chain of Responsibility, ELK Stack*)
   - **Quantified Outcome** (e.g., *<100ms*, *150+ entregas/mês*, *+30% velocidade*, *5.000+ requisições recuperadas*)
2. **Rich Bullet Granularity (4–10+ bullets per major role):** Write distinct bullets covering different facets of each role—(a) Leadership/Squads/Process, (b) Architecture/Patterns, (c) Core Backend/Stack Delivery, (d) Frontend/Integrations, (e) Databases/Messaging/Cloud, (f) Quality/Testing/Observability/Security. That allows downstream 3-page CVs to pick the exact 2–4 bullets that match a job description verbatim or lightly condensed.
3. **Complete Chronology Without Gaps:** Include every verified role in reverse chronological order, including overlapping/parallel consulting, teaching, and entrepreneurship periods (clearly noting timelines as verified across workspace files).
4. **Canonical Sections:**
   - Contact Header (Body only, clickable LinkedIn + Website `your-website.example.com` + GitHub links)
   - Horizontal Line Separator
   - Professional Summary (`RESUMO PROFISSIONAL` / `PROFESSIONAL SUMMARY`)
   - Horizontal Line Separator
   - Academic Education & Languages (`FORMAÇÃO ACADÊMICA` / `EDUCATION`)
   - Horizontal Line Separator
   - Professional Experience (`EXPERIÊNCIA PROFISSIONAL` / `PROFESSIONAL EXPERIENCE`)
   - Horizontal Line Separator
   - Highlights (`DESTAQUES` / `KEY ACCOMPLISHMENTS`)
   - Horizontal Line Separator
   - Courses & Certifications (`CURSOS` / `CERTIFICATIONS & COURSES`) + Technical Skills Matrix (when applicable to regional template)

---

## 3. Downstream Consumption Rules (for Other Skills & Agents)

1. **`application-kit-builder`:**
   - When tailoring a CV for a specific job, check `1- CVs/<Country>/Master<MatchingSpecialization>/` (or `MasterSoftwareEngineer` / `MasterTechLead` / `MasterSoftwareArchitect`) **first**.
   - Select the top relevant bullets and highlights from the Master CV, condense older/less-relevant roles into 1–2 high-signal lines so the output fits **<= 3 pages**, and never introduce unverified claims absent from the Master CV / STAR cases.
2. **`cv-ats-auditor`:**
   - Cross-check dates, employer names, and metrics in any tailored CV against the corresponding regional Master CV dictionary. Flag invented metrics or dropped critical proof points that exist in the Master CV.
3. **Updating the Dictionary:**
   - Whenever the candidate adds a new STAR case, completes a course, finishes a project, or updates a role, update the Master CV first (`CV<CandidateName>V<n+1>.docx`—never overwrite), then propagate to tailored CVs as needed.
