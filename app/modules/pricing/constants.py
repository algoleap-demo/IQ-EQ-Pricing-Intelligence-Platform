"""Pricing Engine (POC4) Constants and Hardcoded Data."""

import os
import json

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "..", "data", "New", "pricing_config.json")

# Default Fallbacks
SERVICE_CATALOG = [
    {"module_id": "Fund Admin", "fee_basis": "bps_aum", "default_rate_bps": 12.0, "min_annual_fee": 50000},
    {"module_id": "AIFM", "fee_basis": "bps_aum", "default_rate_bps": 8.0, "min_annual_fee": 75000},
    {"module_id": "Depositary", "fee_basis": "bps_aum", "default_rate_bps": 4.5, "min_annual_fee": 40000},
    {"module_id": "Middle Office", "fee_basis": "fixed_annual", "default_rate_bps": 0, "min_annual_fee": 60000},
    {"module_id": "Transfer Agency", "fee_basis": "per_investor", "default_rate_bps": 0, "min_annual_fee": 25000},
    {"module_id": "ESG", "fee_basis": "fixed_annual", "default_rate_bps": 0, "min_annual_fee": 20000},
    {"module_id": "Onboarding", "fee_basis": "setup", "default_rate_bps": 0, "min_annual_fee": 15000},
]

AUM_TIERS = [
    {"tier_min": 0, "tier_max": 100_000_000, "multiplier": 1.00},
    {"tier_min": 100_000_000, "tier_max": 500_000_000, "multiplier": 0.85},
    {"tier_min": 500_000_000, "tier_max": 1_000_000_000, "multiplier": 0.70},
    {"tier_min": 1_000_000_000, "tier_max": float("inf"), "multiplier": 0.55},
]

JURISDICTION_PREMIUMS = {"LU": 1.00, "NL": 0.95, "FR": 1.08, "IT": 1.12}
FUND_TYPE_PREMIUMS = {"PE": 1.15, "Infra": 1.10, "RE": 1.05, "Debt": 1.00, "Hedge": 1.25}

COST_RATIOS = {
    "Fund Admin": 0.55,
    "AIFM": 0.45,
    "Depositary": 0.40,
    "Middle Office": 0.60,
    "Transfer Agency": 0.50,
    "ESG": 0.35,
    "Onboarding": 0.70,
}

COMPLEXITY_MULTIPLIER = 1.35

# Load from JSON config if present
if os.path.exists(CONFIG_PATH):
    try:
        with open(CONFIG_PATH, "r") as f:
            config = json.load(f)
            
        SERVICE_CATALOG = config.get("service_catalog", SERVICE_CATALOG)
        
        json_tiers = config.get("aum_tiers", [])
        if json_tiers:
            AUM_TIERS = []
            for t in json_tiers:
                t_max = float("inf") if t.get("tier_max") == "inf" else float(t.get("tier_max", 0))
                AUM_TIERS.append({
                    "tier_min": float(t.get("tier_min", 0)),
                    "tier_max": t_max,
                    "multiplier": float(t.get("multiplier", 1.0))
                })
                
        JURISDICTION_PREMIUMS = config.get("jurisdiction_premiums", JURISDICTION_PREMIUMS)
        FUND_TYPE_PREMIUMS = config.get("fund_type_premiums", FUND_TYPE_PREMIUMS)
        COST_RATIOS = config.get("cost_ratios", COST_RATIOS)
        COMPLEXITY_MULTIPLIER = float(config.get("complexity_multiplier", COMPLEXITY_MULTIPLIER))
    except Exception as e:
        print(f"Error loading pricing config JSON: {e}. Using default fallback constants.")
