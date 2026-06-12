import os
import sys
import numpy as np
import pandas as pd
import xgboost as xgb
import pickle

# Configuration
NUM_SAMPLES = 900
MODEL_PATH = os.path.join("models", "pricing_win_propensity.pkl")

def generate_data(n):
    np.random.seed(42)
    discount = np.random.uniform(0.0, 0.30, n)
    incumbent = np.random.binomial(1, 0.3, n)
    competitor = np.random.binomial(1, 0.6, n)
    aum = 10**(np.random.uniform(7.0, 9.7, n))
    
    base_logit = -0.5
    logit = (
        base_logit 
        + 8.5 * (discount - 0.12) 
        + 1.7 * incumbent 
        - 1.5 * competitor 
        - 0.45 * (np.log10(aum) - 8.3)
    )
    
    prob = 1.0 / (1.0 + np.exp(-logit))
    won = np.random.binomial(1, prob)
    
    return pd.DataFrame({
        "discount": discount,
        "incumbent": incumbent,
        "competitor": competitor,
        "aum": aum,
        "won": won
    })

def main():
    print(f"Generating {NUM_SAMPLES} synthetic deals...")
    df = generate_data(NUM_SAMPLES)
    
    X = df[["discount", "incumbent", "competitor", "aum"]]
    y = df["won"]
    
    print("Training XGBoost Classifier...")
    model = xgb.XGBClassifier(
        n_estimators=100,
        max_depth=3,
        learning_rate=0.1,
        use_label_encoder=False,
        eval_metric="logloss",
        random_state=42
    )
    model.fit(X, y)
    
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)
        
    print(f"Model saved to {MODEL_PATH}")

if __name__ == "__main__":
    main()
