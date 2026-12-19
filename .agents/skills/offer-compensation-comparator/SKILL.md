---
name: offer-compensation-comparator
description: >-
  Compare CLT, PJ, and international USD/EUR contractor compensation packages
  side-by-side and prepare salary negotiation scripts. Use when evaluating job
  offers, target rates, or contract conversions.
---

# Offer & Compensation Comparator (CLT vs. PJ vs. USD/EUR Contractor)

Use this skill to compare offers objectively across Brazil **CLT**, Brazil **PJ**, and **International Remote Contractor (USD/EUR)**—remembering from `AGENTS.md` that the candidate accepts all three models and never filters jobs out by contract type.

## Workflow

1. **Collect Offer Inputs** (ask concisely for missing numbers or use explicit assumptions):
   - **Contract Type:** `CLT`, `PJ`, or `USD_CONTRACTOR` / `EUR_CONTRACTOR`
   - **Gross Monthly / Annual Pay** (plus 13th, bonus/PLR, equity if applicable)
   - **Benefits & Allowances:** VA/VR, health/dental, equipment, paid PTO/holidays, FGTS/severance context
   - **Tax / FX Assumptions:** Current BRL exchange rate, Simples Nacional effective rate (including Fator R / export PIS-COFINS-ISS exemptions for international software export when applicable—confirm exact rate with accountant).
2. **Run Quantitative Comparison:**
   - Use [comp_calc.py](./scripts/comp_calc.py) to compute annualized net take-home, effective monthly net equivalent (including 13th + 1/3 vacation + FGTS for CLT, and unpaid PTO adjustment for PJ/Contractor), and breakeven hourly/monthly rates:
     `python3 .agents/skills/offer-compensation-comparator/scripts/comp_calc.py --clt-gross 18000 --clt-benefits 1800 --pj-gross 24000 --usd-monthly 5500 --usd-brl 5.80`
   - Review qualitative factors using [references/br-intl-tax-checklist.md](./references/br-intl-tax-checklist.md).
3. **Deliver Decision Memo & Negotiation Script:**
   - Side-by-side summary table (**Gross**, **Est. Net Monthly Eq.**, **Annualized Net + Reserves**, **Risk/Upside**).
   - Clear recommendation based on the candidate's dual-track goals (immediate income stability vs. USD leverage vs. Tech Lead/Architect scope).
   - Ready-to-send negotiation counter-offer script (in EN or PT-BR) anchored on 17+ years of architecture/leadership impact, not personal expenses.
