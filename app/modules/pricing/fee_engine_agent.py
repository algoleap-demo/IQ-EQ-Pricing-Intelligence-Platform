"""Layer 2: Deterministic Fee Engine for Pricing."""

from typing import Dict, Any, List
from app.modules.pricing.constants import (
    SERVICE_CATALOG,
    AUM_TIERS,
    JURISDICTION_PREMIUMS,
    FUND_TYPE_PREMIUMS,
    COST_RATIOS,
    COMPLEXITY_MULTIPLIER,
)

def get_aum_multiplier(aum: float) -> float:
    for tier in AUM_TIERS:
        if tier["tier_min"] <= aum < tier["tier_max"]:
            return tier["multiplier"]
    return AUM_TIERS[-1]["multiplier"]

def compute_fee(scope_inputs: Dict[str, Any]) -> Dict[str, Any]:
    """
    Computes the baseline fee schedule given scoping inputs.
    """
    aum = float(scope_inputs.get("aum", 0))
    jurisdiction = scope_inputs.get("jurisdiction", "LU")
    fund_type = scope_inputs.get("fund_type", "PE")
    investors = int(scope_inputs.get("investors", 0))
    entities = int(scope_inputs.get("entities", 0))
    selected_modules = scope_inputs.get("modules", [])
    is_complex = scope_inputs.get("is_complex", False)

    aum_mult = get_aum_multiplier(aum)
    jur_prem = JURISDICTION_PREMIUMS.get(jurisdiction, 1.0)
    fund_prem = FUND_TYPE_PREMIUMS.get(fund_type, 1.0)
    comp_mult = COMPLEXITY_MULTIPLIER if is_complex else 1.0

    global_mult = aum_mult * jur_prem * fund_prem * comp_mult

    line_items = []
    total_fee = 0.0
    total_cost = 0.0

    for svc in SERVICE_CATALOG:
        mod_id = svc["module_id"]
        if mod_id not in selected_modules:
            continue

        fee_basis = svc["fee_basis"]
        base_rate = svc["default_rate_bps"]
        min_fee = svc["min_annual_fee"]

        calc_fee = 0.0
        if fee_basis == "bps_aum":
            calc_fee = (aum * base_rate / 10000.0) * global_mult
        elif fee_basis == "fixed_annual":
            calc_fee = min_fee * global_mult
        elif fee_basis == "per_investor":
            calc_fee = (investors * 500) * global_mult  # arbitrary $500 per investor
        elif fee_basis == "setup":
            calc_fee = min_fee * global_mult

        final_fee = max(calc_fee, min_fee)
        cost = final_fee * COST_RATIOS.get(mod_id, 0.5)

        line_items.append({
            "module_id": mod_id,
            "fee_basis": fee_basis,
            "calculated_fee_eur": round(final_fee, 2),
            "cost_eur": round(cost, 2),
            "margin_pct": round((final_fee - cost) / final_fee * 100, 1) if final_fee > 0 else 0,
        })
        total_fee += final_fee
        total_cost += cost

    blended_margin = round((total_fee - total_cost) / total_fee * 100, 1) if total_fee > 0 else 0

    return {
        "line_items": line_items,
        "total_fee_eur": round(total_fee, 2),
        "total_cost_eur": round(total_cost, 2),
        "blended_margin_pct": blended_margin,
        "global_multiplier": round(global_mult, 3),
        "effective_bps": round((total_fee / aum * 10000), 2) if aum > 0 else 0,
    }
