"""Layer 4: ML Win-Propensity Agent."""

import os
import pickle
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple

# Path to the trained model
MODEL_PATH = os.path.join("models", "pricing_win_propensity.pkl")

# Cached model
_model = None

def get_model():
    global _model
    if _model is None:
        if os.path.exists(MODEL_PATH):
            with open(MODEL_PATH, "rb") as f:
                _model = pickle.load(f)
        else:
            # Fallback mock model if not trained yet
            _model = "MOCK"
    return _model

def optimize_discount(scope_inputs: Dict[str, Any], base_fee: float, cost: float) -> Dict[str, Any]:
    """
    Simulates win probability across 0-30% discounts and finds the profit-maximizing discount.
    """
    model = get_model()
    
    aum = float(scope_inputs.get("aum", 0))
    incumbent = 1 if scope_inputs.get("incumbent") else 0
    competitor = 1 if scope_inputs.get("competitor") else 0
    
    discounts = np.arange(0.0, 0.31, 0.01)
    
    best_discount = 0.0
    max_expected_profit = -float("inf")
    best_win_prob = 0.0
    
    curve = []
    
    for d in discounts:
        if model == "MOCK":
            base_logit = -0.5
            logit = (
                base_logit 
                + 8.5 * (d - 0.12) 
                + 1.7 * incumbent 
                - 1.5 * competitor 
                - 0.45 * (np.log10(max(aum, 1)) - 8.3)
            )
            prob = 1.0 / (1.0 + np.exp(-logit))
        else:
            df = pd.DataFrame([{
                "discount": d,
                "incumbent": incumbent,
                "competitor": competitor,
                "aum": aum
            }])
            prob = model.predict_proba(df)[0][1]
            
        fee_at_discount = base_fee * (1 - d)
        profit_at_discount = fee_at_discount - cost
        expected_profit = prob * profit_at_discount
        
        curve.append({
            "discount_pct": float(round(d * 100, 1)),
            "win_prob": float(round(prob, 3)),
            "fee_eur": float(round(fee_at_discount, 2)),
            "margin_eur": float(round(profit_at_discount, 2)),
            "expected_profit_eur": float(round(expected_profit, 2))
        })
        
        if expected_profit > max_expected_profit:
            max_expected_profit = expected_profit
            best_discount = d
            best_win_prob = prob
            
    rec_fee = base_fee * (1 - best_discount)
    rec_margin_pct = (rec_fee - cost) / rec_fee * 100 if rec_fee > 0 else 0
    
    return {
        "recommended_discount_pct": float(round(best_discount * 100, 1)),
        "recommended_win_prob": float(round(best_win_prob, 3)),
        "recommended_fee_eur": float(round(rec_fee, 2)),
        "recommended_margin_pct": float(round(rec_margin_pct, 1)),
        "curve": curve
    }
