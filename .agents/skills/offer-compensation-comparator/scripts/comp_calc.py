#!/usr/bin/env python3
"""Compare CLT, PJ (Brazil), and International USD/EUR contractor compensation."""

from __future__ import annotations

import argparse
import json
import sys


def estimate_clt_monthly_net(gross: float, benefits: float, eff_tax_rate: float) -> dict:
    """Estimate CLT monthly net take-home plus annualized reserves (13th, vacation 1/3, FGTS)."""
    net_salary = gross * (1.0 - eff_tax_rate)
    annual_cash_net = net_salary * 12.0 + net_salary * (1.0 + 1.0 / 3.0) + benefits * 12.0
    annual_fgts = gross * 0.08 * 13.3333
    return {
        "model": "CLT",
        "gross_monthly_brl": round(gross, 2),
        "monthly_net_salary_brl": round(net_salary, 2),
        "monthly_benefits_brl": round(benefits, 2),
        "effective_monthly_cash_eq_brl": round(annual_cash_net / 12.0, 2),
        "effective_monthly_total_with_fgts_brl": round((annual_cash_net + annual_fgts) / 12.0, 2),
        "annual_total_with_fgts_brl": round(annual_cash_net + annual_fgts, 2),
    }


def estimate_pj_monthly_net(
    gross_brl: float,
    tax_rate: float,
    accountant_fee: float,
    self_benefits: float,
    unpaid_vacation_months: float,
    model_name: str,
    fx_fee_rate: float = 0.0,
) -> dict:
    """Estimate PJ or foreign contractor net monthly equivalent after tax, fees, benefits, and PTO."""
    gross_after_fx = gross_brl * (1.0 - fx_fee_rate)
    working_months = max(0.0, 12.0 - unpaid_vacation_months)
    annual_gross_brl = gross_after_fx * working_months
    annual_net_cash = annual_gross_brl * (1.0 - tax_rate) - (accountant_fee + self_benefits) * 12.0
    return {
        "model": model_name,
        "gross_monthly_brl": round(gross_brl, 2),
        "effective_monthly_cash_eq_brl": round(annual_net_cash / 12.0, 2),
        "annual_net_cash_brl": round(annual_net_cash, 2),
        "assumptions": {
            "tax_rate": tax_rate,
            "fx_fee_rate": fx_fee_rate,
            "unpaid_vacation_months": unpaid_vacation_months,
            "accountant_fee_brl": accountant_fee,
            "self_benefits_brl": self_benefits,
        },
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="CLT vs. PJ vs. USD/EUR contractor comparator.")
    parser.add_argument("--clt-gross", type=float, default=0.0, help="Monthly CLT gross salary in BRL.")
    parser.add_argument("--clt-benefits", type=float, default=1500.0, help="Monthly CLT non-taxable benefits in BRL.")
    parser.add_argument("--clt-tax-rate", type=float, default=0.22, help="Estimated effective CLT INSS+IRPF rate (default 0.22).")

    parser.add_argument("--pj-gross", type=float, default=0.0, help="Monthly domestic PJ gross in BRL.")
    parser.add_argument("--pj-tax-rate", type=float, default=0.10, help="Estimated Simples Nacional + pro-labore rate (default 0.10).")

    parser.add_argument("--usd-monthly", type=float, default=0.0, help="Monthly USD contractor rate.")
    parser.add_argument("--usd-brl", type=float, default=5.80, help="USD/BRL exchange rate.")
    parser.add_argument("--eur-monthly", type=float, default=0.0, help="Monthly EUR contractor rate.")
    parser.add_argument("--eur-brl", type=float, default=6.20, help="EUR/BRL exchange rate.")
    parser.add_argument("--export-tax-rate", type=float, default=0.06, help="Estimated PJ export effective tax rate (default 0.06).")
    parser.add_argument("--fx-fee-rate", type=float, default=0.01, help="FX spread/transfer fee rate (default 0.01).")

    parser.add_argument("--accountant-fee", type=float, default=350.0, help="Monthly PJ accountant cost in BRL.")
    parser.add_argument("--self-benefits", type=float, default=1800.0, help="Monthly self-funded health/benefits in BRL.")
    parser.add_argument("--unpaid-vacation-months", type=float, default=0.5, help="Unpaid PTO months/year for PJ/Contractor (default 0.5).")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    comparisons = []

    if args.clt_gross > 0:
        comparisons.append(
            estimate_clt_monthly_net(args.clt_gross, args.clt_benefits, args.clt_tax_rate)
        )
    if args.pj_gross > 0:
        comparisons.append(
            estimate_pj_monthly_net(
                args.pj_gross,
                args.pj_tax_rate,
                args.accountant_fee,
                args.self_benefits,
                args.unpaid_vacation_months,
                "PJ_BR",
            )
        )
    if args.usd_monthly > 0:
        comparisons.append(
            estimate_pj_monthly_net(
                args.usd_monthly * args.usd_brl,
                args.export_tax_rate,
                args.accountant_fee,
                args.self_benefits,
                args.unpaid_vacation_months,
                "CONTRACTOR_USD",
                fx_fee_rate=args.fx_fee_rate,
            )
        )
    if args.eur_monthly > 0:
        comparisons.append(
            estimate_pj_monthly_net(
                args.eur_monthly * args.eur_brl,
                args.export_tax_rate,
                args.accountant_fee,
                args.self_benefits,
                args.unpaid_vacation_months,
                "CONTRACTOR_EUR",
                fx_fee_rate=args.fx_fee_rate,
            )
        )

    if not comparisons:
        print("Provide at least one positive --clt-gross, --pj-gross, --usd-monthly, or --eur-monthly.", file=sys.stderr)
        return 1

    print(json.dumps({"comparisons": comparisons}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
