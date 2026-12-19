# Experience Selection & Page Budgeting Rules

Because **font sizes and page borders must never be altered** (`Montserrat 11pt` / `Arial 18pt` on the Brazil template; `Arial 17pt/15pt/10pt` on the US `MultiLang/CVTemplateV2.docx` template) and **every included job experience must retain full bullets**, page length is controlled strictly by **curating which job experiences and project/skill details are included** (`2–3 pages` for Brazil; **maximum 2 pages** for The US).

---

## 1. How to Rank & Pick Job Experiences

Score each employer from the Master CV dictionary against the requested CV or job description:

1. **Primary Stack Match (High Weight):** Exact match on core languages/frameworks (e.g., PHP 8.x, Laravel, Symfony, Zend, Magento for PHP roles; Java/Spring for Java roles; Python/AWS/AI for Python roles; React/Next/Vue/Node for FullStack JS/TS).
2. **Role & Seniority Match (High Weight):**
   - *Tech Lead:* Prioritize roles with squad creation/management, Scrum/Kanban, mentoring, PR approvals, cross-team architecture, and DORA/delivery outcomes (e.g., your roles leading squads, mentoring, and shipping features).
   - *Software Architect:* Prioritize roles with DDD, Clean/Hexagonal, Strangler Fig, AWS Serverless/SageMaker, ELK observability, atomic stock microservices, and FinOps (e.g., your roles owning cloud architecture, DDD boundaries, and scalability).
   - *Senior IC / Full-Stack:* Prioritize hands-on end-to-end delivery, high-scale APIs, frontend + backend integration, testing, and performance tuning (e.g., your hands-on end-to-end delivery roles).
   - *Java / Python / C# / Multi-Lang:* Prioritize roles where that exact language or polyglot interoperability was actually used (e.g., roles where you genuinely used that exact stack).
3. **Recency & Scale Impact:** Prefer recent roles (2018–2026) and iconic high-scale proof points (e.g., your highest-scale production reliability or latency win) over older general roles when space is tight.

---

## 2. Typical 2–3 Page Content Budget (`MasterPHPTechLead` Template at `11pt`)

At `Montserrat 11pt` with `0.30"` top/bottom and `0.20"` left/right margins on A4:

- **Page 1:**
  - Contact Header + Horizontal Separator
  - `RESUMO PROFISSIONAL` (1–2 concise paragraphs, ~8–12 lines) + Separator
  - `FORMAÇÃO ACADÊMICA` (2 degrees + 2 languages, 4 lines) + Separator
  - `EXPERIÊNCIA PROFISSIONAL` — Role #1 (3–4 bullets) + start of Role #2
- **Page 2:**
  - Continuation of Role #2 + Role #3 (3–4 bullets) + Role #4 (3–4 bullets)
- **Page 3:**
  - Optional Role #5 (3–4 bullets, if directly relevant and fits cleanly without spilling onto Page 4)
  - `DESTAQUES` (3–4 concise items) + Separator
  - `COMPETÊNCIAS TÉCNICAS E DE LIDERANÇA` (3–5 grouped lines) or `CURSOS E CERTIFICAÇÕES` (top 6–10 most relevant courses)

### Typical 2-Page Content Budget (`US MultiLang V2` Template at `10pt` Arial)

At `Arial 10pt` with `0.20"` top/bottom and `0.125"` effective left/right borders on US Letter (no Summary section):

- **Page 1:**
  - Compact Contact Header (Name `17pt`, clickable Website, Email, LinkedIn, GitHub) + Separator
  - `Education` (2–3 concise lines) + Separator
  - `Experience` — Top 3 most relevant roles (each with 2–4 impact bullets + `Leveraged knowledge in ...`)
- **Page 2:**
  - Optional 4th high-signal role (e.g., a high-signal older role if directly relevant and fits within 2 pages)
  - Separator + `Projects` (or `Projects and Highlights`) — 2–4 concise project/highlight entries with links/metrics
  - Separator + `Skills` — concise `Proficient:` / `Frameworks & Cloud:` / `Prior Experience:` lines

---

## 3. Tuning Loop When Page Count Is Out of Bounds

Never touch font sizes, line spacing, margins, or page borders. Never drop a kept role below 3 bullets. Instead:

- **If `page_count` exceeds the regional maximum (`> 3` for Brazil; `> 2` for The US):**
  1. On Brazil: trim optional bottom `CURSOS E CERTIFICAÇÕES` / `DESTAQUES`; on US: trim secondary items in `Projects and Highlights` or condense `Skills` lines without shrinking fonts.
  2. Drop the **least relevant job experience** (keeping full bullets intact for the remaining roles!).
  3. Tighten overly verbose bullet prose slightly (without removing metrics, tech stack, or dropping below 3 bullets per role).
- **If a Brazil CV has `page_count < 2` (only 1 page):**
  1. Add the **next most relevant job experience** from the Master CV with **3–4 verified bullets**.
  2. Add `DESTAQUES` (3–4 items) and/or `COMPETÊNCIAS TÉCNICAS E DE LIDERANÇA` / top relevant `CURSOS E CERTIFICAÇÕES`.

---

## 4. Bullet Construction Standard (3–4 Bullets Per Role)

Each bullet follows:
`[Bold Lead-In Topic]: [Strong Action Verb] + [System/Team Context] + [Exact Technologies & Architecture Patterns] + [Quantified Business/Engineering Outcome]`

- Aim for **2–4 lines per bullet** so 3–4 bullets per job experience read cleanly, carry full ATS keywords, and stay grounded 100% in the Master CV dictionary and `My STAR cases/`.
