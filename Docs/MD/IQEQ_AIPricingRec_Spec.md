**algoleap**

**AI-Assisted Pricing Recommendation**

ML Model · XGBoost + SHAP · LLM Natural Language · Snowflake

_Product Specification & Intern Build Guide_

IQ-EQ New Business & Relationship Management · June 2026

_Privileged & Confidential_

# **1\. Purpose & Problem Statement**

This document is the complete specification and step-by-step build guide for the AI-Assisted Pricing Recommendation engine — a machine learning system that takes the parameters of a new IQ-EQ mandate and returns a data-driven fee recommendation, confidence score, explainability breakdown, and comparable deal set.

**The problem this solves**

When quoting a new mandate, relationship managers had no data-driven starting point. Pricing was anchored to the last deal they remembered, not the best comparable. Senior pricing knowledge was not systematically captured or reusable. A new RM in any jurisdiction started from zero. This system changes that — encoding institutional pricing judgment into a model that any RM can query in seconds.

## **1.1 What the system produces**

Given a new mandate's parameters, the system returns:

- A recommended fee range in basis points (e.g. 20–24 bps) with a central point estimate
- A confidence score (0–1) based on how many comparable historical mandates were found
- A SHAP-based explainability breakdown — which factors drive the fee up or down and by how much
- The top comparable mandates from history that support the recommendation
- A natural language summary the RM can read, understand, and use in a client conversation

## **1.2 What it does NOT do**

- It does not set fees automatically — the RM always makes the final call
- It does not access external market data in v1 — it benchmarks against IQ-EQ's own history
- It does not replace relationship judgment on client sensitivity or strategic pricing

# **2\. System Architecture**

The system has five components. Each can be built, tested, and validated independently before integration.

| **Component** | **What it does** | **Technology** |
| --- | --- | --- |
| Data pipeline | Ingest, clean and feature-engineer mandate data | Python · pandas · dbt · Snowflake |
| ML model | Predict fee (bps) from mandate features | XGBoost regressor · scikit-learn |
| SHAP explainability | Explain which features drive each prediction | SHAP library · TreeExplainer |
| LLM narrative layer | Translate model output into plain English | Claude / GPT-4o · Anthropic SDK |
| API + UI | Expose the system to relationship managers | FastAPI · React · Snowflake connector |

## **2.1 Request flow**

- RM fills in mandate parameters in the UI (or submits via API)
- Parameters are feature-engineered into the model input vector
- XGBoost model predicts a fee (bps) with a prediction interval
- SHAP TreeExplainer computes feature contributions for that specific prediction
- The model output + SHAP values + top comparable mandates are sent to the LLM
- LLM generates a plain English recommendation summary
- Response returned to UI: fee range, confidence, SHAP chart data, narrative, comps

**Why XGBoost + SHAP, not a neural network**

XGBoost is the right choice for this problem: tabular data, ~200–500 training records, need for explainability. Neural networks need thousands of records to generalise and are black boxes. XGBoost is transparent, fast, and SHAP gives exact feature attributions — which matters enormously for a pricing tool where the RM needs to explain the number to a client.

# **3\. Data Requirements & Feature Engineering**

## **3.1 Training data — mandate records**

The model is trained on historical IQ-EQ mandates. Each record requires the fields below. For the demo, the intern will generate 200 synthetic records; in production these come from Salesforce CRM and the contract management system.

| **Feature** | **Description** | **Type / Range** |
| --- | --- | --- |
| fund_type | PE / PD / RE / HF / Infrastructure | Categorical (5 values) |
| domicile | Luxembourg / Cayman / Ireland / Jersey / Other | Categorical (5 values) |
| aum_usd_m | Target AUM in USD millions | Numeric (50–2,000) |
| share_classes | Number of share classes | Integer (1–8) |
| reg_count | Number of regulatory obligations | Integer (0–6) |
| service_count | Number of bundled services | Integer (1–5) |
| currency_count | Number of reporting currencies | Integer (1–5) |
| investor_base | Institutional EU / US / Global / Family Office | Categorical (4 values) |
| has_aifmd | AIFMD obligation present | Binary (0/1) |
| has_sfdr | SFDR Article 8 or 9 obligation | Binary (0/1) |
| has_depositary | Depositary service included | Binary (0/1) |
| complexity_score | Pre-computed complexity score (Section 4) | Integer (0–100) |
| fee_bps | Target variable — agreed fee in basis points | Numeric (5–35) — LABEL |

## **3.2 Feature engineering steps**

Raw mandate fields must be transformed before model training. The intern builds a feature_engineering.py module that applies these transformations consistently to both training data and new inference requests.

| **Transformation** | **How to implement** |
| --- | --- |
| One-hot encode fund_type | pd.get_dummies(df\['fund_type'\]) — produces 5 binary columns |
| One-hot encode domicile | pd.get_dummies(df\['domicile'\]) — produces 5 binary columns |
| One-hot encode investor_base | pd.get_dummies(df\['investor_base'\]) — produces 4 binary columns |
| Log-transform aum_usd_m | np.log1p(df\['aum_usd_m'\]) — compresses the AUM distribution |
| Scale numeric features | sklearn StandardScaler on aum_usd_m, share_classes, reg_count, service_count, currency_count, complexity_score |
| Interaction: AUM × complexity | New column: log_aum × complexity_score — captures high-complexity large-AUM discount |
| Drop fee_bps from inference | fee_bps is the label — never included in the feature vector at inference time |

**Important**

The StandardScaler must be fit ONLY on training data and then saved to disk (scaler.pkl). At inference time, load the saved scaler — never refit on the new request. This is one of the most common mistakes interns make and it causes silent prediction errors.

# **4\. Complexity Scoring — Supporting Feature**

The complexity_score feature is a deterministic weighted score computed before model training. It is both a feature in the XGBoost model and a standalone signal shown to the RM in the UI.

| **Component** | **Scoring logic** | **Max pts** |
| --- | --- | --- |
| AUM tier | &lt;$100M=0, $100–300M=5, $300–600M=10, $600M–1.5B=15, &gt;$1.5B=18 | 18  |
| Share classes | 1=0, 2=5, 3=10, 4=15, 5+=20 | 20  |
| Regulatory scope | +4 per regulation (AIFMD, FATCA, MiFID II, SFDR-8, SFDR-9, DORA) | 24  |
| Domicile loading | Luxembourg=8, Ireland=6, Cayman=4, Jersey=5, Other=3 | 8   |
| Service bundle | +3 per service (Fund admin, Depositary, AIFM, Inv. reporting, Tax) | 15  |
| Currency count | 1=0, 2=3, 3=6, 4+=9 | 9   |
| Investor base | Inst. EU=4, Inst. US=3, Global=4, Family Office=2 | 4   |

**Implementation note**

Build this as compute_complexity_score(mandate: dict) -> int in scoring.py. It must be deterministic — same inputs always produce the same score. Unit-test with 10 cases before using it as a feature.

# **5\. ML Model Specification — XGBoost Regressor**

## **5.1 Model objective**

Train an XGBoost regression model that predicts fee_bps (a continuous value between 5 and 35) from the engineered feature vector. The model must also produce prediction intervals so the UI can show a fee range, not just a point estimate.

## **5.2 Hyperparameters (starting point)**

xgb_params = {

'objective': 'reg:squarederror',

'n_estimators': 200,

'max_depth': 4, # Keep shallow — prevents overfitting on small data

'learning_rate': 0.05,

'subsample': 0.8,

'colsample_bytree': 0.8,

'min_child_weight': 3, # Higher value = more conservative

'reg_alpha': 0.1, # L1 regularisation

'reg_lambda': 1.0, # L2 regularisation

'random_state': 42,

}

\# Use cross-validation to tune — do NOT just optimise for training RMSE

from sklearn.model_selection import cross_val_score

scores = cross_val_score(model, X_train, y_train, cv=5, scoring='neg_root_mean_squared_error')

print(f'CV RMSE: {-scores.mean():.2f} ± {scores.std():.2f} bps')

## **5.3 Prediction intervals**

XGBoost does not natively produce prediction intervals. Use quantile regression with two additional models to produce a lower bound and upper bound.

\# Train three models: central estimate + lower/upper quantiles

model_p50 = XGBRegressor(\*\*xgb_params, objective='reg:squarederror')

model_p15 = XGBRegressor(\*\*xgb_params, objective='reg:quantileerror', quantile_alpha=0.15)

model_p85 = XGBRegressor(\*\*xgb_params, objective='reg:quantileerror', quantile_alpha=0.85)

model_p50.fit(X_train, y_train)

model_p15.fit(X_train, y_train)

model_p85.fit(X_train, y_train)

\# At inference:

pred_central = model_p50.predict(X_new)\[0\] # e.g. 22.1 bps

pred_low = model_p15.predict(X_new)\[0\] # e.g. 19.8 bps

pred_high = model_p85.predict(X_new)\[0\] # e.g. 24.4 bps

\# Round to 1 decimal and present as range: '20–24 bps'

## **5.4 Confidence score**

The confidence score (0–1) reflects how well-supported the prediction is by comparable training examples. Compute it from the density of training points near the prediction.

def compute_confidence(X_new, X_train, y_train, y_pred, k=8):

'''

Find k nearest training neighbours by feature distance.

Confidence = 1 - (std of their fees / mean of their fees)

High confidence = neighbours have similar fees to each other.

'''

from sklearn.neighbors import NearestNeighbors

nn = NearestNeighbors(n_neighbors=k, metric='euclidean')

nn.fit(X_train)

distances, indices = nn.kneighbors(X_new)

neighbour_fees = y_train\[indices\[0\]\]

cv = neighbour_fees.std() / neighbour_fees.mean() # coefficient of variation

confidence = max(0.0, min(1.0, 1 - cv)) # invert: low cv = high confidence

return round(confidence, 2)

## **5.5 Model evaluation targets**

| **Metric** | **Target for demo acceptance** |
| --- | --- |
| Cross-validated RMSE | < 2.5 bps on 5-fold CV (synthetic data) |
| R² on held-out test set | \> 0.75 |
| Mean absolute error | < 2.0 bps |
| Prediction interval coverage | 80–90% of test points fall within p15–p85 interval |
| Feature importance | complexity_score and aum_usd_m should be top-2 features |

# **6\. SHAP Explainability**

SHAP (SHapley Additive exPlanations) attributes the predicted fee to individual features for each specific mandate. This is what allows the RM to say to a client: 'The Luxembourg domicile adds 3.2 bps, the three share classes add 2.1 bps, and the AIFMD obligation adds 1.8 bps.'

## **6.1 Computing SHAP values**

import shap

\# Create explainer from the trained central model

explainer = shap.TreeExplainer(model_p50)

\# At inference for a single mandate:

shap_values = explainer.shap_values(X_new) # shape: (1, n_features)

base_value = explainer.expected_value # average prediction on training data

\# Pair feature names with their SHAP contributions

feature_names = X_train.columns.tolist()

contributions = dict(zip(feature_names, shap_values\[0\]))

\# Sort by absolute contribution (most impactful first)

sorted_contributions = sorted(contributions.items(), key=lambda x: abs(x\[1\]), reverse=True)

\# Example output:

\# \[('complexity_score', +3.2), ('domicile_Luxembourg', +2.8),

\# ('log_aum', -1.5), ('has_depositary', +1.2), ...\]

## **6.2 Human-readable SHAP labels**

The raw feature names from the model are machine-readable (e.g. domicile_Luxembourg, log_aum). Map them to human labels for the UI and LLM narrative.

| **Model feature name** | **Human-readable label** |
| --- | --- |
| domicile_Luxembourg | Luxembourg domicile loading |
| domicile_Cayman | Cayman Islands domicile |
| domicile_Ireland | Ireland domicile |
| log_aum | AUM scale (volume discount) |
| share_classes | Share class complexity |
| reg_count | Regulatory obligation count |
| has_aifmd | AIFMD compliance requirement |
| has_sfdr | SFDR reporting requirement |
| has_depositary | Depositary service bundle |
| service_count | Service bundle breadth |
| complexity_score | Overall mandate complexity |
| log_aum_x_complexity | High-complexity large-AUM factor |

## **6.3 What to show in the UI**

- Top 5 SHAP drivers shown as a horizontal bar chart — positive values in green (fees up), negative in amber (fees down)
- Base fee label: 'Starting from the average of X bps, your mandate adjusts as follows:'
- Each bar labelled with the human-readable name and the bps contribution (e.g. +2.8 bps)
- Sum of all SHAP values + base value should equal the central prediction — verify this in tests

# **7\. LLM Narrative Layer**

The LLM receives the model output (fee range, confidence, SHAP values, comparable mandates) and generates a plain English summary the RM can read and use. It does not re-do the analysis — it translates and contextualises the model's output.

## **7.1 System prompt**

You are a pricing analyst at IQ-EQ, a global investor services firm.

You receive the output of a machine learning model that recommends a fee for a new

fund administration mandate. Your job is to write a clear, professional 3–4 sentence

summary that a relationship manager can use when briefing their client.

RULES:

1\. Only use the data provided. Do not invent numbers or cite sources not given.

2\. Always state the recommended fee range and confidence level.

3\. Name the top 2–3 factors driving the fee, using plain English (not model jargon).

4\. If confidence is below 0.65, note that comparable mandates are limited

and the recommendation should be treated as indicative.

5\. Keep it to 3–4 sentences. No bullet points. Professional but conversational.

6\. End with one sentence about what the RM should watch in negotiation

(e.g. 'If the client asks to reduce share classes, the fee can move to the lower

end of the range.').

## **7.2 User message template**

Mandate: {fund_type} fund, domiciled in {domicile}, AUM ${aum_usd_m}M,

{share_classes} share classes, regulatory scope: {regulatory_scope}.

Model recommendation:

\- Central fee: {pred_central:.1f} bps

\- Fee range: {pred_low:.1f}–{pred_high:.1f} bps

\- Confidence: {confidence:.0%}

\- Base average (training data): {base_value:.1f} bps

Top fee drivers (SHAP contributions):

{shap_summary} ← formatted as 'Factor: +X.X bps' per line, top 5 only

Most comparable historical mandates:

{comparable_mandates} ← one line per mandate: type, domicile, AUM, fee

Write the pricing recommendation summary for the relationship manager.

## **7.3 LLM settings**

| **Parameter** | **Value** |
| --- | --- |
| Model | claude-sonnet-4-6 (primary) or gpt-4o (fallback) |
| Temperature | 0.2 — slightly creative for natural prose, not pure factual recall |
| Max tokens | 300 — sufficient for 3–4 sentences, prevents rambling |
| Top-p | 0.9 |

# **8\. Comparable Mandate Retrieval**

The system surfaces the top comparable historical mandates alongside the model prediction. These give the RM evidence to anchor the fee conversation. They are retrieved using cosine similarity on embeddings, the same approach as the Pricing Copilot spec.

## **8.1 Embedding and retrieval**

- Each historical mandate is embedded using OpenAI text-embedding-3-small (1,536 dims)
- Text representation: '{fund_type} fund in {domicile}, ${aum_usd_m}M AUM, {share_classes} share classes, {regulatory_scope}, {services}, complexity {complexity_score}, fee {fee_bps}bps'
- Embeddings stored in Pinecone index (same index as Pricing Copilot if built jointly)
- At inference: embed the new mandate description, query Pinecone for top-8 by cosine similarity
- Filter: only return Won mandates with similarity > 0.70
- Return top-5 after filtering for display

## **8.2 What to display per comparable mandate**

| **Field** | **Display format** |
| --- | --- |
| Fund type + domicile | e.g. 'PE · Luxembourg' |
| AUM | e.g. '$420M' |
| Fee | e.g. '21 bps' |
| Similarity score | e.g. '94% similar' — shown as a pill badge |
| Complexity score | e.g. '68 / 100' |
| Outcome | Won — only show Won mandates |

# **9\. Step-by-Step Build Guide for the Intern**

Complete steps in order. Each step has a precise task description and a Done When criterion. Do not move to the next step until the current one passes its Done When test.

**Before you start — prerequisites**

Python 3.11+ · pip install xgboost shap scikit-learn pandas numpy openai anthropic pinecone-client fastapi uvicorn python-dotenv joblib · npm install react react-dom axios recharts · API keys: OpenAI (embeddings) + Anthropic (narrative) + Pinecone (free tier). Store in .env — never commit to git.

**PHASE 1 — DATA (Days 1–2)**

|     |     |
| --- | --- |
| **1** | **Generate synthetic training data**<br><br>Create generate_data.py producing 200 mandate records as data/mandates.csv. Follow the feature list in Section 3.1. Distribution: 35% PE, 20% PD, 15% RE, 15% HF, 15% Infra. AUM range $50M–$2B. Fee range 8–32 bps correlated with complexity (higher complexity = higher fee, with ±3 bps noise). Include 40 'lost' mandates. |

Done when: mandates.csv has 200 rows, all columns populated, Pearson correlation between complexity_score and fee_bps > 0.60 on Won mandates. Verify with: df.corr()\['fee_bps'\].

|     |     |
| --- | --- |
| **2** | **Build complexity scoring function**<br><br>Create scoring.py with compute_complexity_score(mandate: dict) -> int using the formula in Section 4. Write test_scoring.py with 10 unit tests covering minimum mandate (expect ~12), maximum mandate (expect ~92), and boundary cases for each scoring component. |

Done when: pytest test_scoring.py — all 10 tests pass. Apply to all 200 records and add complexity_score column to mandates.csv.

|     |     |
| --- | --- |
| **3** | **Build feature engineering pipeline**<br><br>Create feature_engineering.py with two functions: (1) fit_and_save_preprocessor(df, path='models/preprocessor.pkl') — fits one-hot encoders and StandardScaler on training data and saves them, (2) transform_mandate(mandate: dict, preprocessor_path='models/preprocessor.pkl') -> np.ndarray — loads saved preprocessor and transforms a single new mandate for inference. |

Done when: transform_mandate({'fund_type':'PE','domicile':'Luxembourg','aum_usd_m':450,...}) returns a 1D numpy array of the correct length. Verify array length matches number of features (should be ~22 after one-hot encoding).

**PHASE 2 — MODEL TRAINING (Days 3–4)**

|     |     |
| --- | --- |
| **4** | **Train the XGBoost model — central estimate**<br><br>Create train_model.py. Load mandates.csv, filter to Won mandates only for training (excluded Lost mandates — they may have been lost on price, which would corrupt the fee signal). Apply feature engineering. Split 80/20 train/test with random_state=42. Train model_p50 with params from Section 5.2. Save to models/model_p50.pkl using joblib. |

Done when: Test set RMSE &lt; 3.0 bps. R² &gt; 0.70. Print both metrics. models/model_p50.pkl exists and can be loaded with joblib.load().

|     |     |
| --- | --- |
| **5** | **Train quantile models for prediction interval**<br><br>In the same train_model.py, train model_p15 (quantile_alpha=0.15) and model_p85 (quantile_alpha=0.85) using the same training set. Save both to models/model_p15.pkl and models/model_p85.pkl. Verify prediction interval coverage: on the test set, what % of true fee values fall within \[p15, p85\]? Target: 70–90%. |

Done when: Three model files exist in models/. Coverage test prints a percentage between 70% and 90%. If outside range, adjust quantile_alpha values.

|     |     |
| --- | --- |
| **6** | **Implement SHAP explainability**<br><br>Create explain.py with get_shap_explanation(X_new: np.ndarray, feature_names: list) -> dict. It should: (1) load model_p50, (2) create shap.TreeExplainer, (3) compute shap_values for X_new, (4) pair with human-readable labels from Section 6.2, (5) return {'base_value': float, 'contributions': \[{'label': str, 'value': float}\]} sorted by abs(value) descending. |

Done when: get_shap_explanation on a test mandate returns a dict where sum(contributions) + base_value ≈ model_p50.predict(X_new) (within 0.01 bps rounding). This is the SHAP identity check — it must pass.

|     |     |
| --- | --- |
| **7** | **Implement confidence scoring**<br><br>Add compute_confidence(X_new, X_train, y_train, k=8) -> float to explain.py using the k-nearest-neighbours approach in Section 5.4. Test on 20 mandates from the training set — mandates that are very similar to many training examples should score > 0.80. An unusual mandate (very large AUM + unusual jurisdiction combination) should score < 0.60. |

Done when: Confidence scores are bounded 0–1. A Luxembourg PE mandate at $400M scores > 0.78. A $1.8B Mauritius HF mandate scores < 0.65. Print both to verify.

**PHASE 3 — EMBEDDING & RETRIEVAL (Days 5–6)**

|     |     |
| --- | --- |
| **8** | **Generate mandate embeddings and load into Pinecone**<br><br>Create embed_mandates.py. For each Won mandate, generate a text representation string (see Section 8.1), call OpenAI text-embedding-3-small, and upsert into a Pinecone index named 'iqeq-pricing-recs' with all mandate fields as metadata. Use mandate_id as the vector ID. |

Done when: Pinecone index has 160 vectors (Won mandates only). A test query for 'Luxembourg PE $450M AIFMD 3 share classes' returns at least 5 results with similarity > 0.75.

|     |     |
| --- | --- |
| **9** | **Build comparable mandate retrieval function**<br><br>Create retrieval.py with get_comparable_mandates(mandate: dict, top_k=5) -> list\[dict\]. It should embed the mandate description, query Pinecone, filter to similarity > 0.70, and return the top-k sorted by similarity. Each result includes: fund_type, domicile, aum_usd_m, fee_bps, similarity_score, complexity_score. |

Done when: get_comparable_mandates for a Luxembourg PE $450M mandate returns 5 results, all with similarity > 0.70, all Luxembourg or Ireland PE funds. No Cayman HF funds should appear in the top 5.

**PHASE 4 — LLM NARRATIVE (Days 7–8)**

|     |     |
| --- | --- |
| **10** | **Build the LLM narrative generator**<br><br>Create narrative.py with generate_narrative(mandate: dict, prediction: dict, shap_explanation: dict, comparable_mandates: list) -> str. Construct the user message from the template in Section 7.2. Call Claude/GPT with the system prompt from Section 7.1. Return the narrative string. Add error handling — if the LLM call fails, return a plain template-formatted fallback string. |

Done when: generate_narrative returns a string of 3–4 sentences that: (1) states the fee range, (2) mentions confidence, (3) names 2–3 fee drivers by human-readable name, (4) includes a negotiation note. Review 5 test outputs manually to confirm quality.

**PHASE 5 — INFERENCE PIPELINE (Days 9–10)**

|     |     |
| --- | --- |
| **11** | **Build the end-to-end inference function**<br><br>Create recommender.py with recommend_fee(mandate: dict) -> dict. It should call: (1) compute_complexity_score, (2) transform_mandate, (3) model predictions (p15, p50, p85), (4) compute_confidence, (5) get_shap_explanation, (6) get_comparable_mandates, (7) generate_narrative. Return a single dict with all outputs. |

Done when: recommend_fee({'fund_type':'PE','domicile':'Luxembourg','aum_usd_m':450,'share_classes':3,'regulatory_scope':\['AIFMD','FATCA'\],'services':\['Fund admin','Depositary'\]}) returns a dict with keys: fee_central, fee_low, fee_high, confidence, shap_contributions, comparable_mandates, narrative. All values populated.

|     |     |
| --- | --- |
| **12** | **Build FastAPI backend**<br><br>Create api.py with a FastAPI app. Expose: POST /recommend {mandate fields as JSON body} -> full recommendation dict. GET /health -> {status: 'ok', model_version: str}. GET /mandates -> paginated list of all training mandates. Add input validation using Pydantic — reject requests with missing Required fields with a 422 error and clear message. |

Done when: curl test of POST /recommend with a valid mandate returns a full recommendation in < 10 seconds. Invalid input (missing fund_type) returns HTTP 422 with a human-readable error. /health returns 200.

**PHASE 6 — UI (Days 11–12)**

|     |     |
| --- | --- |
| **13** | **Build the React mandate input form**<br><br>Create a React app (npx create-react-app pricing-rec-ui). Build a MandateForm component with controlled inputs for all Required fields: fund_type (dropdown), domicile (dropdown), aum_usd_m (slider $50M–$2B), share_classes (1–8 stepper), regulatory_scope (multi-select checkboxes: AIFMD, FATCA, MiFID II, SFDR-8, SFDR-9), services (multi-select). Style in Algoleap green brand (#1A4A2E, #5BAD72). |

Done when: Form renders correctly in Chrome. All inputs are controlled (React state). Submit button calls POST /recommend via axios. Loading spinner shows during the API call.

|     |     |
| --- | --- |
| **14** | **Build the recommendation results panel**<br><br>Build a RecommendationPanel component that displays the API response. It must show: (1) Fee range hero — large '20–24 bps' display with central estimate, (2) Confidence badge — colour-coded: green >0.80, amber 0.60–0.80, red <0.60, (3) SHAP bar chart using Recharts — horizontal bars, positive green, negative amber, (4) LLM narrative text block, (5) Comparable mandates table — 5 rows with similarity badge. |

Done when: A complete recommendation renders correctly. SHAP bars are readable with human-readable labels. Comparable mandates table shows similarity scores. Confidence badge changes colour based on value.

**PHASE 7 — DEMO PREP (Day 13)**

|     |     |
| --- | --- |
| **15** | **Test 12 representative mandates end to end**<br><br>Create demo_mandates.json with 12 pre-defined mandate inputs covering: 3 Luxembourg PE mandates at different AUM tiers, 2 Cayman mandates, 2 Irish mandates, 1 SFDR Article 9 mandate, 2 high-complexity mandates (5+ share classes), 2 simple mandates (1 share class, low reg). Run all 12 through the full pipeline and review outputs. Document expected fee range for each. |

Done when: All 12 mandates return sensible fee ranges. Complex mandates score higher than simple ones. SFDR Article 9 mandate scores higher than equivalent Article 8. No runtime errors. Response times all < 12 seconds.

|     |     |
| --- | --- |
| **16** | **Record walkthrough video and prepare handover notes**<br><br>Record a Loom video (max 4 minutes) demonstrating: mandate input form, the fee recommendation with SHAP chart, the comparable mandates table, and the LLM narrative. Write a one-page handover note covering: how to run the app locally, how to retrain the model with new data, and any known limitations of the synthetic training data vs real data. |

Done when: Loom link shared with the Algoleap team. Handover note is in the repo as HANDOVER.md. README.md updated with full setup instructions.

# **10\. Project File Structure**

iqeq-pricing-recommendation/

├── data/

│ ├── mandates.csv # Synthetic training data (Step 1)

│ └── mandates_won.csv # Won mandates only — used for training

├── models/

│ ├── model_p50.pkl # Central prediction model (Step 4)

│ ├── model_p15.pkl # Lower bound quantile model (Step 5)

│ ├── model_p85.pkl # Upper bound quantile model (Step 5)

│ └── preprocessor.pkl # Fitted scaler + encoders (Step 3)

├── backend/

│ ├── .env # API keys — NEVER commit to git

│ ├── generate_data.py # Step 1

│ ├── scoring.py # Step 2

│ ├── feature_engineering.py # Step 3

│ ├── train_model.py # Steps 4–5

│ ├── explain.py # Steps 6–7

│ ├── embed_mandates.py # Step 8

│ ├── retrieval.py # Step 9

│ ├── narrative.py # Step 10

│ ├── recommender.py # Step 11

│ ├── api.py # Step 12

│ └── tests/

│ ├── test_scoring.py # Step 2

│ ├── test_features.py # Step 3

│ └── test_recommender.py # Step 11

├── frontend/

│ └── pricing-rec-ui/ # React app (Steps 13–14)

├── demo/

│ └── demo_mandates.json # Step 15

├── HANDOVER.md # Step 16

└── README.md # Full setup and run instructions

# **11\. Acceptance Criteria**

## **11.1 ML model criteria**

| **Criterion** | **Pass test** |
| --- | --- |
| CV RMSE < 2.5 bps | Print 5-fold CV scores in train_model.py — all folds must be < 3.0 bps |
| R² > 0.75 | sklearn r2_score on held-out test set — print value |
| SHAP identity check | sum(shap_values) + base_value ≈ model_p50.predict(X) within 0.01 |
| Confidence bounded 0–1 | Assert: 0 <= confidence <= 1 for all 12 demo mandates |
| Interval coverage 70–90% | Print coverage percentage from Step 5 validation |
| Complex > simple fee | PE Luxembourg 5 share classes AIFMD SFDR must predict > PE Luxembourg 1 share class no regs |

## **11.2 System criteria**

| **Criterion** | **Pass test** |
| --- | --- |
| End-to-end response < 12s | Time 5 runs of recommend_fee() — all under 12 seconds |
| Invalid input rejected | POST /recommend without fund_type → HTTP 422 with message |
| Narrative is 3–4 sentences | Count sentences in 10 narrative outputs — all must be 3 or 4 |
| Narrative cites fee range | Every narrative must contain the fee range numbers |
| Comparables are plausible | For Luxembourg PE, all 5 comparables are Luxembourg or Ireland PE — manual review |
| No hallucinated fees | LLM narrative fee number must match model output ± 0.5 bps |
| Preprocessor not refit | Re-running recommend_fee 10 times on same input gives identical output |

# **12\. Cost Estimate — Demo Build**

| **Item** | **Estimated cost** |
| --- | --- |
| OpenAI embeddings — 160 Won mandates × 1,536 dims | ~$0.01 one-time |
| Model training compute — XGBoost on 200 rows | $0.00 (CPU only, < 30 seconds) |
| LLM narrative calls — dev testing (~400 calls × 300 tokens) | ~$1.20 (Claude Sonnet) |
| LLM calls during demo (~60 calls) | ~$0.18 |
| Pinecone free tier | $0.00 |
| Total estimated build and demo cost | ~$1.50–2.00 USD |

# **13\. Suggested Timeline**

| **Day(s)** | **Phase** | **Deliverable** |
| --- | --- | --- |
| 1–2 | Data & scoring | 200-record CSV with complexity scores |
| 3–4 | Model training | Three XGBoost models saved, evaluation metrics printed |
| 5–6 | Embedding & retrieval | Pinecone loaded, comparable retrieval tested |
| 7–8 | LLM narrative | Narrative generator producing 3–4 sentence summaries |
| 9–10 | Inference pipeline & API | recommend_fee() end to end, FastAPI running |
| 11–12 | React UI | Input form + recommendation panel rendering correctly |
| 13  | Demo prep & handover | 12 mandates tested, Loom video recorded, README complete |

# **14\. Questions & Escalation**

| **Situation** | **Who to contact** |
| --- | --- |
| CV RMSE > 3.5 bps after hyperparameter tuning | Review data generation — fee/complexity correlation may be too noisy |
| SHAP identity check fails | Check that the same model and same preprocessor are used for both prediction and SHAP — escalate to project lead immediately |
| Pinecone comparables not relevant | Review embedding text format — add more discriminating fields to the text string |
| LLM narrative cites wrong fee numbers | Tighten user message template — make the fee range more prominent, escalate if persists |
| Any step > 1.5× estimated time | Sync with project lead — do not proceed without alignment |

**Final reminder**

The goal is a reliable 13-day demo build, not a production-grade system. If you must cut scope, cut the UI polish — not the ML accuracy or SHAP explainability. A correct model with a basic UI is better than a beautiful UI with a broken model. The SHAP chart is the most important UI element — prioritise it above everything else in the frontend.