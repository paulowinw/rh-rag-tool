---
name: interview-prep-and-mock
description: >-
  Prepare company- and position-specific interview playbooks, map verified
  STAR cases from `My STAR cases/`, and run realistic mock interviews in EN or
  PT-BR. Use when the user asks for advice to pass an interview at a specific
  company/position or wants a mock interview session.
---

# Interview Prep & Mock Coach (Company & Position-Specific)

Use this skill to help **<YOUR_FULL_NAME>** pass interviews by tailoring preparation to the **exact company, business model, interview stage, and target role** (Senior PHP/FullStack, Tech Lead PHP, Software Architect PHP + AWS, or Multi-language Big Tech).

## Mode A: Company & Position Interview Playbook

When preparing advice to pass an interview for a specific company/position:

1. **Gather Ground Truth:**
   - Read the job description, any notes in `2- Opportunities/<Country>/<Company - Role>/`, and existing `Keywords.md` / `Introduction.md`.
   - Use `web_search` (if needed and allowed) or local research notes to identify the company's product, engineering scale, regulatory/domain pressures (e.g., fintech/payments, logistics, e-commerce, telecom, SaaS), and typical interview loop.
   - Read relevant stories in `My STAR cases/` using `.agents/skills/application-kit-builder/scripts/docx_helper.py` (warn if any file is 0 bytes / cloud-only).
2. **Build `InterviewPrep.md`** inside `2- Opportunities/<Country>/<Company - Role>/` following [references/company-prep-framework.md](./references/company-prep-framework.md):
   - **What This Company Actually Screens For** (by stage: Recruiter/HR -> Technical/Architecture -> CTO/Executive).
   - **Role-Calibrated Framing** (e.g., for Senior IC emphasize hands-on code, testing, concurrency/idempotency; for Tech Lead emphasize squad delivery, mentoring, code review standards, cross-team alignment; for Architect emphasize DDD boundaries, AWS FinOps, ADRs, reliability).
   - **Mapped STAR Cases Matrix:** Top 5–7 likely behavioral/technical questions mapped to verified stories in `My STAR cases/` (e.g., high-scale resilience, API integration/observability, async pipelines, design patterns, or stakeholder alignment stories).
   - **Likely Technical & System Design Deep Dives** tailored to their stack.
   - **High-Signal Questions for the candidate to Ask** (showing Tech Lead / Architect maturity).
   - **Trap / Red-Flag Warnings** specific to this company or stage.

## Mode B: Interactive Mock Interview (HR Manager Style)

When running a live mock interview:

1. **Confirm Parameters** (if not stated): language (**EN** or **PT-BR**), stage (**HR Screening**, **Hiring Manager/Tech Lead Behavioral**, **System Design/Architecture**, or **CTO/Executive**), and strictness (**Standard** vs. **Strict HR Manager**).
2. **Run Turn-by-Turn Realism:**
   - Ask **one realistic question at a time** in the target language.
   - Wait for the candidate's answer, then probe with 1–2 realistic follow-ups ("What did *you* personally decide?", "What metric moved?", "Why not use a queue/outbox instead?").
3. **Evaluate Against Rubric:**
   - Score using [the Mock Interview Rubric](../cv-ats-auditor/references/scoring-rubric.md) (1–5 on STAR Structure, Ownership, Seniority Fit, Clarity, Stakeholder Maturity).
   - Provide a **rewritten upgrade** of weak answers grounded strictly in the candidate's real facts.
