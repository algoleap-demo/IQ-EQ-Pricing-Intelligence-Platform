# IQ-EQ Pricing Intelligence Platform — Handover & Runbook

**For:** Engineers or consultants taking over deployment, demos, or hardening.  
**Architecture & Integration:** See [`README.md`](README.md) and [`Docs/pricing_engine_overview.md`](Docs/pricing_engine_overview.md).

---

## 1. Repository Layout (What Matters)

| Path | Purpose |
|------|---------|
| `app/main.py` | FastAPI app, routes, and main entry point. |
| `app/modules/pricing/` | Core pricing orchestrator and the 7 layers of intelligence (Fee Engine, ML Optimizer, Proposal Agent). |
| `app/static/` | Frontend single-page application (UI), styles, and assets. |
| `backend/` | Copilot RAG pipeline including intent routing, vector retrieval, and context assembly. |
| `data/New/` | Active production data including `pricing_config.json`, `copilot_mandates.csv`, and account datasets. |
| `models/` | ML model artifacts (e.g. `pricing_win_propensity.pkl`). |

---

## 2. Environment Variables (`.env`)

Create `.env` at the **repo root**. You can copy from `.env.example`.

| Variable | Required for | Notes |
|----------|----------------|-------|
| `PINECONE_API_KEY` | **Copilot** (Vector Search) | Required for Copilot RAG capabilities. |
| `AZURE_OPENAI_API_KEY` | **Proposal Generation & Copilot** | If missing, falls back to local heuristic mode. |
| `AZURE_OPENAI_ENDPOINT` | Azure LLM features | E.g. `https://your-resource.openai.azure.com/` |
| `AZURE_OPENAI_DEPLOYMENT`| Azure LLM features | The deployment name for the model. |

---

## 3. Run Locally

To execute the frontend and backend perfectly, simply double-click or run the included batch file from your terminal:

```cmd
start_app.bat
```

This script will automatically:
1. Create a virtual environment (`.venv`) if one does not exist.
2. Activate the virtual environment.
3. Install the required dependencies from `requirements.txt`.
4. Open your default web browser to the application dashboard (**http://127.0.0.1:8011**).
5. Start the backend and frontend server.

Alternatively, you can run the commands manually:

```bash
cd <repo-root>
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
python app/main.py
```

---

## 4. ML Model Training

The XGBoost win-propensity model is used for Layer 4 (Win Propensity Optimizer). If `models/pricing_win_propensity.pkl` does not exist, the system will use a heuristic fallback.

To train the model:
```bash
python app/scripts/train_win_propensity.py
```

---

## 5. Modifying Pricing Rules

Pricing rules are entirely configuration-driven and do not require code changes. Edit `data/New/pricing_config.json` to update:
- Service catalog and fee rates
- AUM tier discounts
- Jurisdiction and fund-type premiums

---

## 6. Common Failures

| Symptom | Likely cause | Mitigation |
|---------|--------------|------------|
| Proposals or Copilot failing | Missing or invalid `AZURE_OPENAI_API_KEY` | Ensure API key is correct in `.env`. Application should gracefully fallback to heuristics if Azure OpenAI fails. |
| Vector search errors | Pinecone connection issues | Verify `PINECONE_API_KEY` in `.env`. |
| Port 8011 in use | Another service is binding to 8011 | Change the port configuration in `app/main.py`. |

---

## 7. Extending for Production

- No production **auth/RBAC** on routes yet.
- Needs integration with live CRM (currently uses CSV snapshots).

*Handover version: 2026.*
