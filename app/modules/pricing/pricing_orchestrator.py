import asyncio
import os
import math
import pandas as pd
from app.modules.pricing.fee_engine_agent import compute_fee
from app.modules.pricing.propensity_agent import optimize_discount
from app.modules.pricing.proposal_agent import generate_proposal_narrative

CSV_PATH = os.path.join("data", "New", "copilot_mandates.csv")

def find_comparable_deals(fund_type: str, domicile: str, aum: float, services: list) -> list:
    """
    Reads copilot_mandates.csv and retrieves top 4 closest comparable mandates.
    """
    if not os.path.exists(CSV_PATH):
        # Fallback mocks if file doesn't exist
        ft_name = {"PE": "PE", "Infra": "Infra", "RealEstate": "RE", "Debt": "Debt", "Hedge": "Hedge"}.get(fund_type, "PE")
        return [
            {"name": f"Ardent Cap. IV", "meta": f"{ft_name} · {domicile} · €{round(aum * 0.85)}m", "bps": 18.2, "disc": 8, "won": True},
            {"name": f"Vega Capital Eu.", "meta": f"{ft_name} · cross-border · €{round(aum * 1.2)}m", "bps": 19.8, "disc": 12, "won": True},
            {"name": f"Pinnacle PE SICAV", "meta": f"{ft_name} · {domicile} · €{round(aum * 0.6)}m", "bps": 20.4, "disc": 5, "won": True},
            {"name": f"Meridian Fund II", "meta": f"{ft_name} · competitor take-out · €{round(aum * 1.05)}m", "bps": 17.6, "disc": 15, "won": False}
        ]
    
    try:
        df = pd.read_csv(CSV_PATH)
        # Calculate similarity scores
        comps = []
        input_service_count = len(services)
        
        # Mapping frontend types to CSV types
        ft_map = {"PE": "PE", "Infra": "Infrastructure", "RealEstate": "RE", "Debt": "PD", "Hedge": "Hedge"}
        csv_ft = ft_map.get(fund_type, fund_type)
        
        for _, row in df.iterrows():
            sim = 100
            
            # Type similarity
            if str(row["fund_type"]).strip().lower() != csv_ft.strip().lower():
                sim -= 15
                
            # Domicile similarity
            if str(row["domicile"]).strip().lower() != domicile.strip().lower():
                sim -= 15
                
            # AUM similarity
            row_aum = float(row["aum_usd_m"])
            aum_diff = abs(row_aum - aum)
            sim -= min(30, (aum_diff / max(aum, 1)) * 40)
            
            # Service count similarity
            row_services = str(row["services"]).split(",")
            row_service_count = len(row_services)
            sim -= min(20, abs(row_service_count - input_service_count) * 5)
            
            comps.append({
                "name": str(row["fund_name"]),
                "meta": f"{row['fund_type']} · {row['domicile']} · €{int(row_aum)}m",
                "bps": float(row["fee_bps"]),
                "disc": int(row.get("complexity_score", 50)) % 15 + 2, # Mocking a realistic discount from complexity
                "won": str(row["outcome"]).strip().lower() == "won",
                "similarity": int(round(sim))
            })
            
        # Sort by similarity and take top 4
        comps.sort(key=lambda x: x["similarity"], reverse=True)
        return comps[:4]
    except Exception as e:
        print(f"Error loading comparables: {e}")
        return []

def calculate_shap_values(fund_type: str, domicile: str, aum: float, services: list, is_complex: bool, scope_inputs: dict = None, opt_results: dict = None) -> list:
    """
    Computes SHAP price drivers (bps contributions) dynamically.
    Uses the trained XGBoost model if available.
    """
    # Features in order: discount, incumbent, competitor, aum
    discount_val = 0.0
    if opt_results:
        discount_val = float(opt_results.get("recommended_discount_pct", 0.0)) / 100.0
    elif scope_inputs:
        discount_val = float(scope_inputs.get("discount", 0.0)) / 100.0
        
    incumbent_val = 1 if (scope_inputs and scope_inputs.get("incumbent")) else 0
    competitor_val = 1 if (scope_inputs and scope_inputs.get("competitor")) else 0
    
    # Load model
    from app.modules.pricing.propensity_agent import get_model
    model = get_model()
    
    if model != "MOCK" and hasattr(model, "predict_proba"):
        try:
            import shap
            # We must pass the exact features to the explainer
            X_explain = pd.DataFrame([{
                "discount": discount_val,
                "incumbent": incumbent_val,
                "competitor": competitor_val,
                "aum": aum
            }])
            explainer = shap.TreeExplainer(model)
            shap_values = explainer.shap_values(X_explain)
            
            # For binary classification, TreeExplainer returns a list of arrays (for classes) or a array.
            if isinstance(shap_values, list):
                vals = shap_values[1][0]
            else:
                if len(shap_values.shape) > 1 and shap_values.shape[0] == 1:
                    vals = shap_values[0]
                else:
                    vals = shap_values
            
            scale = 12.0
            shap_list = [
                {"label": "Discount applied", "val": float(round(vals[0] * scale, 2))},
                {"label": "Incumbent advantage", "val": float(round(vals[1] * scale, 2))},
                {"label": "Competitor presence", "val": float(round(vals[2] * scale, 2))},
                {"label": "AUM volume scale", "val": float(round(vals[3] * scale, 2))}
            ]
            
            shap_list.sort(key=lambda x: abs(x["val"]), reverse=True)
            return shap_list
        except Exception as e:
            print(f"Error computing real SHAP: {e}. Falling back to heuristic SHAP.")
            
    # Heuristic SHAP fallback
    shap_list = []
    
    # 1. Domicile factor
    dom_val = {"LU": 1.2, "Luxembourg": 1.2, "NL": 0.8, "Netherlands": 0.8, "FR": -0.5, "France": -0.5}.get(domicile, 0.0)
    shap_list.append({"label": f"Domicile premium ({domicile})", "val": dom_val})
    
    # 2. Fund type factor
    ft_val = {"PE": 1.8, "Infra": 1.1, "RealEstate": 0.5, "Debt": -0.2, "Hedge": 2.5}.get(fund_type, 0.0)
    shap_list.append({"label": f"Fund type factor ({fund_type})", "val": ft_val})
    
    # 3. Complexity
    cx_val = 2.4 if is_complex else 0.0
    shap_list.append({"label": "Complexity multiplier", "val": cx_val})
    
    # 4. AUM volume discount
    aum_val = -(math.log10(max(aum, 1)) - 2.0) * 1.5
    shap_list.append({"label": "AUM scale (vol. discount)", "val": round(aum_val, 2)})
    
    # 5. Service bundle breadth
    svc_val = len(services) * 0.22
    shap_list.append({"label": "Service bundle breadth", "val": round(svc_val, 2)})
    
    shap_list.sort(key=lambda x: abs(x["val"]), reverse=True)
    return shap_list

def find_crm_signals(scope_inputs: dict) -> dict:
    """
    Reads cross_tab_signals.csv and retrieves true CRM signals.
    """
    path = os.path.join("data", "New", "cross_tab_signals.csv")
    default_signals = {
        "account_id": "ACME-NEW-TEMP",
        "account_health": 0.50,
        "next_best_action": "new",
        "strategic_fit": 0.50,
        "bucket": "B",
        "confidence": "Moderate"
    }
    if not os.path.exists(path):
        return default_signals
    try:
        df = pd.read_csv(path)
        account_id = scope_inputs.get("account_id")
        row = None
        if account_id and account_id in df["account_id"].values:
            row = df[df["account_id"] == account_id].iloc[0]
        else:
            jur = scope_inputs.get("jurisdiction", "LU")
            ft = scope_inputs.get("fund_type", "PE")
            aum = float(scope_inputs.get("aum", 0.0))
            ft_map = {"PE": "PE", "Infra": "Infra", "RealEstate": "RealEstate", "Debt": "Debt"}
            csv_ft = ft_map.get(ft, ft)
            matches = df[(df["pricing_jurisdiction"] == jur) & (df["fund_type_pricing"] == csv_ft)]
            if not matches.empty:
                # Find closest AUM
                matches = matches.copy()
                matches["aum_diff"] = (matches["aum_eur"] - aum).abs()
                row = matches.sort_values(by="aum_diff").iloc[0]
        if row is not None:
            health = float(row["account_health"]) if not pd.isna(row["account_health"]) else 0.5
            fit = float(row["strategic_fit"]) if not pd.isna(row["strategic_fit"]) else 0.5
            confidence = str(row["confidence"]) if not pd.isna(row["confidence"]) else "Moderate"
            bucket = str(row["bucket"]) if not pd.isna(row["bucket"]) else "B"
            action = str(row["next_best_action"]) if not pd.isna(row["next_best_action"]) else "new"
            return {
                "account_id": str(row["account_id"]),
                "account_health": float(round(health, 3)),
                "next_best_action": action.strip().lower(),
                "strategic_fit": float(round(fit, 3)),
                "bucket": bucket.strip(),
                "confidence": confidence.strip()
            }
        return default_signals
    except Exception as e:
        print(f"Error loading CRM signals: {e}")
        return default_signals

def find_approvers(scope_inputs: dict) -> dict:
    """
    Reads copilot_mandates.csv and retrieves L1, L2, and CFO approvers.
    """
    default_approvers = {
        "l1_approver": "Lukas Schmidt",
        "l2_approver": "Elena Costa",
        "cfo_approver": "Alexander Hoffmann"
    }
    if not os.path.exists(CSV_PATH):
        return default_approvers
        
    try:
        df = pd.read_csv(CSV_PATH)
        account_id = scope_inputs.get("account_id")
        row = None
        
        # Match 1: By account_id
        if account_id and account_id in df["account_id"].values:
            row = df[df["account_id"] == account_id].iloc[0]
        else:
            # Match 2: By domicile (jurisdiction) and fund_type
            jur = scope_inputs.get("jurisdiction")
            ft = scope_inputs.get("fund_type")
            
            domicile_map = {"LU": "Luxembourg", "IE": "Ireland", "FR": "France", "NL": "Netherlands"}
            csv_dom = domicile_map.get(jur, jur)
            
            ft_map = {"PE": "PE", "Infra": "Infrastructure", "RealEstate": "RE", "Debt": "PD", "Hedge": "Hedge"}
            csv_ft = ft_map.get(ft, ft)
            
            matches = df[(df["domicile"].str.lower() == str(csv_dom).lower()) & 
                         (df["fund_type"].str.lower() == str(csv_ft).lower())]
            
            if not matches.empty:
                row = matches.iloc[0]
            else:
                matches_dom = df[df["domicile"].str.lower() == str(csv_dom).lower()]
                if not matches_dom.empty:
                    row = matches_dom.iloc[0]
                    
        if row is not None:
            l1 = row.get("l1_approver")
            l2 = row.get("l2_approver")
            cfo = row.get("cfo_approver")
            return {
                "l1_approver": str(l1) if pd.notna(l1) else default_approvers["l1_approver"],
                "l2_approver": str(l2) if pd.notna(l2) else default_approvers["l2_approver"],
                "cfo_approver": str(cfo) if pd.notna(cfo) else default_approvers["cfo_approver"]
            }
        return default_approvers
    except Exception as e:
        print(f"Error loading approvers: {e}")
        return default_approvers

async def run_pricing_pipeline(scope_inputs: dict) -> dict:
    
    # Layer 2: Fee Engine
    fee_results = compute_fee(scope_inputs)

    # Layer 4: Win Propensity Optimiser
    opt_results = optimize_discount(scope_inputs, fee_results["total_fee_eur"], fee_results["total_cost_eur"])

    # Layer 5: LLM Narrative
    narrative_results = await generate_proposal_narrative(scope_inputs, fee_results, opt_results)

    # Additional Dynamic Outputs for Frontend Tab 1
    fund_type = scope_inputs.get("fund_type", "PE")
    domicile = scope_inputs.get("jurisdiction", "LU")
    aum = float(scope_inputs.get("aum", 820))
    services = scope_inputs.get("modules", [])
    is_complex = scope_inputs.get("is_complex", False)
    
    comparables = find_comparable_deals(fund_type, domicile, aum, services)
    shap_values = calculate_shap_values(fund_type, domicile, aum, services, is_complex, scope_inputs, opt_results)
    crm_signals = find_crm_signals(scope_inputs)
    approvers = find_approvers(scope_inputs)

    # Combine Results
    final_payload = {
        "scope": scope_inputs,
        "fee_schedule": fee_results,
        "optimization": opt_results,
        "narrative": narrative_results,
        "comparables": comparables,
        "shap": shap_values,
        "crm_signals": crm_signals,
        "approvers": approvers
    }

    return final_payload
