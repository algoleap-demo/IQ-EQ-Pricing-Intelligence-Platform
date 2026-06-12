<p align="center">
  <img src="app/static/assets/image.png" alt="IQ-EQ Logo" width="280" />
</p>

<h1 align="center">IQ-EQ Pricing Intelligence Platform</h1>

<p align="center">
  <strong>AI-Powered Fund Administration Pricing Engine & Proposal Generator</strong><br/>
  <em>Rule-based fee calculation · ML win-propensity optimization · LLM proposal drafting · RAG-powered Copilot</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/XGBoost-FF6600?style=flat-square&logo=xgboost&logoColor=white" alt="XGBoost" />
  <img src="https://img.shields.io/badge/Azure_OpenAI-0078D4?style=flat-square&logo=microsoftazure&logoColor=white" alt="Azure OpenAI" />
  <img src="https://img.shields.io/badge/Pinecone-000?style=flat-square&logo=pinecone&logoColor=white" alt="Pinecone" />
  <img src="https://img.shields.io/badge/SHAP-Explainable_AI-blue?style=flat-square" alt="SHAP" />
</p>

---

## 📋 Overview

The **IQ-EQ Pricing Intelligence Platform** is an internal decision-support tool that transforms how IQ-EQ prices fund administration mandates. It replaces manual, spreadsheet-driven pricing with an automated, data-driven pipeline combining:

- **Deterministic fee calculation** from configurable rate cards, AUM tiers, and jurisdiction/fund-type premiums
- **ML-powered discount optimization** (XGBoost) that simulates 31 discount scenarios to find the profit-maximizing sweet spot
- **Explainable AI** (SHAP) that attributes pricing contributions to individual factors
- **LLM-generated proposals** (Azure OpenAI) with guardrails that prevent the AI from altering any computed figure
- **RAG-powered Copilot** that answers natural-language queries against 180+ historical mandates

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                        BROWSER (Single-Page App)                     │
│  ┌────────────────────────┐  ┌────────────────────────────────────┐  │
│  │   Tab 1: Pricing Engine │  │   Tab 2: Proposal & Approval      │  │
│  │   • Scoping Panel       │  │   • LLM Reasoning Panel           │  │
│  │   • Fee Dashboard       │  │   • Client Proposal Document      │  │
│  │   • Comparables         │  │   • Governance Routing            │  │
│  │   • SHAP Explainer      │  │   • PDF/DOCX Export               │  │
│  │   • CRM Signals         │  │   • CRM Push                     │  │
│  │   • Agent Mesh Logs     │  │                                    │  │
│  └────────────────────────┘  └────────────────────────────────────┘  │
│                          + Pricing Copilot Chatbot                    │
└───────────────────────────────┬──────────────────────────────────────┘
                                │ HTTP (FastAPI)
                                ▼
┌──────────────────────────────────────────────────────────────────────┐
│                          FASTAPI SERVER (app/main.py)                 │
│                                                                      │
│  POST /run/pricing ──────►  Pricing Orchestrator Pipeline            │
│  POST /run/copilot_chat ──► RAG Copilot Backend                     │
│  GET  /run/scenarios ─────► Scenario Preset Loader                   │
└──────────────────────────────┬──────────────────────────────────────┘
                                │
         ┌──────────────────────┼──────────────────────┐
         ▼                      ▼                      ▼
┌─────────────────┐  ┌──────────────────┐  ┌────────────────────┐
│  PRICING AGENTS  │  │  COPILOT (RAG)   │  │   DATA LAYER       │
│                  │  │                  │  │                    │
│ Layer 1: Scope   │  │ Intent Classify  │  │ scoping_inputs.csv │
│ Layer 2: Fee Eng │  │ Vector Retrieval │  │ copilot_mandates   │
│ Layer 3: Comps   │  │ Context Assembly │  │ cross_tab_signals  │
│ Layer 4: ML Opt  │  │ LLM Generation   │  │ accounts.csv       │
│ Layer 5: LLM Nar │  │ Heuristic Fallbk │  │ pricing_config     │
│ Layer 6: CRM Sig │  │                  │  │                    │
│ Layer 7: Gov Rte │  └──────────────────┘  └────────────────────┘
└─────────────────┘           │                       │
         │                    ▼                       │
         │           ┌──────────────┐                 │
         │           │  Pinecone    │                 │
         │           │  Vector DB   │                 │
         │           └──────────────┘                 │
         ▼                                            │
┌─────────────────┐                                   │
│  Azure OpenAI   │◄──────────────────────────────────┘
│  (GPT / Claude) │   LLM for narratives + copilot
└─────────────────┘
```

---

## 📁 Project Structure

```
iqeq-pricing-engine/
│
├── app/                              # Application core
│   ├── main.py                       # FastAPI server — routes & startup
│   ├── modules/
│   │   └── pricing/
│   │       ├── constants.py          # Fee rates, AUM tiers, premiums, cost ratios
│   │       ├── fee_engine_agent.py   # Layer 2 — Deterministic fee calculator
│   │       ├── propensity_agent.py   # Layer 4 — XGBoost win-probability optimizer
│   │       ├── proposal_agent.py     # Layer 5 — LLM narrative generator
│   │       └── pricing_orchestrator.py  # Pipeline orchestrator (all 7 layers)
│   ├── scripts/
│   │   └── train_win_propensity.py   # ML model training script
│   └── static/
│       ├── index.html                # Single-page application (UI)
│       ├── shared_styles.css         # Shared CSS design tokens
│       └── assets/
│           ├── image.png             # IQ-EQ logo (color)
│           ├── logo.png              # IQ-EQ logo (dark variant)
│           └── favicon.svg           # Browser favicon
│
├── backend/                          # Copilot RAG pipeline
│   ├── __init__.py
│   ├── copilot.py                    # Core RAG orchestrator (6 intent handlers)
│   ├── intent.py                     # Query intent classifier
│   ├── retrieval.py                  # Pinecone vector search
│   ├── context.py                    # Context assembly for LLM
│   ├── scoring.py                    # Complexity scoring engine
│   ├── embed_mandates.py             # Mandate embedding pipeline
│   ├── api.py                        # Standalone Copilot API (legacy)
│   └── requirements.txt             # Python dependencies
│
├── data/
│   ├── New/                          # Active production data
│   │   ├── scoping_inputs.csv        # Pre-configured deal parameters
│   │   ├── copilot_mandates.csv      # 180+ historical mandates
│   │   ├── cross_tab_signals.csv     # CRM signals (health, fit, bucket)
│   │   ├── accounts.csv              # Account status registry
│   │   ├── pricing_config.json       # Configurable pricing parameters
│   │   ├── historical_deals.csv      # Extended historical deal data
│   │   ├── mandate_records.csv       # Mandate detail records
│   │   └── new_account_package.json  # New account onboarding template
│   ├── json/                         # Agent mesh output data
│   │   ├── Account_Planning_Output_Final.json
│   │   ├── Agent_Logs_Output_Final.json
│   │   ├── Targeting_Triage_Output_Final.json
│   │   └── Whitespace_Output_Final.json
│   └── raw/                          # Raw CRM source exports
│       ├── accounts.csv
│       ├── contacts.csv
│       ├── opportunities.csv
│       └── ... (+ 6 more CSVs)
│
├── Docs/                             # Project documentation
│   ├── pricing_engine_overview.md    # Business-level platform documentation
│   ├── IQEQ_AIPricingRec_Spec.md    # AI Pricing Recommendation spec
│   ├── IQEQ_PricingCopilot_Spec.md  # Copilot RAG spec
│   ├── Pricing_Engine_POC_Spec_3.md  # POC-3 technical spec
│   ├── analysis_results.md           # Analysis findings
│   └── ... (+ mockups, diagrams)
│
├── .env.example                      # Environment variable template
├── .gitignore                        # Git ignore rules
├── run_server.bat                    # Windows quick-start script
└── README.md                         # ← You are here
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.12+**
- **pip** (or **uv** for faster installs)
- **Pinecone API key** (for Copilot vector search)
- **Azure OpenAI API key** (optional — enables LLM features; falls back to heuristics without it)

### 1. Clone the Repository

```bash
git clone https://github.com/your-org/iqeq-pricing-engine.git
cd iqeq-pricing-engine
```

### 2. Set Up Environment

```bash
# Copy the environment template
cp .env.example .env

# Edit .env with your actual credentials
# At minimum, set PINECONE_API_KEY
```

### 3. Install Dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Train the ML Model (Optional — first time only)

```bash
python app/scripts/train_win_propensity.py
```

This trains the XGBoost win-propensity model and saves it to `models/pricing_win_propensity.pkl`. If the model file doesn't exist, the system falls back to a logistic heuristic.

### 5. Start the Server

```bash
python app/main.py
```

Or on Windows, double-click `run_server.bat`.

The application will be available at **http://127.0.0.1:8011**

---

## ⚙️ Configuration

### Pricing Parameters (`data/New/pricing_config.json`)

All pricing rules are configurable without code changes:

| Parameter | Description | Default |
|---|---|---|
| `service_catalog` | Fee rates and minimum fees per service module | See `constants.py` |
| `aum_tiers` | Volume discount breakpoints (0–100M, 100–500M, 500M–1B, 1B+) | 1.00, 0.85, 0.70, 0.55 |
| `jurisdiction_premiums` | Regulatory premium per domicile (LU, NL, FR, IT) | 1.00, 0.95, 1.08, 1.12 |
| `fund_type_premiums` | Complexity premium per asset class (PE, Infra, RE, Debt, Hedge) | 1.15, 1.10, 1.05, 1.00, 1.25 |
| `cost_ratios` | Internal cost-to-revenue ratios per service | 35%–70% |
| `complexity_multiplier` | Markup for complex fund structures | 1.35 (35%) |

### Environment Variables (`.env`)

| Variable | Required | Description |
|---|---|---|
| `PINECONE_API_KEY` | ✅ | API key for Pinecone vector database |
| `AZURE_OPENAI_API_KEY` | ❌ | Enables LLM features (proposal narratives, copilot responses) |
| `AZURE_OPENAI_ENDPOINT` | ❌ | Azure OpenAI resource endpoint |
| `AZURE_OPENAI_DEPLOYMENT` | ❌ | Model deployment name |
| `AZURE_OPENAI_API_VERSION` | ❌ | API version string |

> **Note:** When Azure OpenAI is not configured, the platform operates in **Local Intelligence Mode** — all features work using heuristic fallbacks instead of LLM calls.

---

## 🔧 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/run/pricing` | Run the full 7-layer pricing pipeline |
| `POST` | `/run/copilot_chat` | Send a natural-language query to the Pricing Copilot |
| `GET` | `/run/scenarios` | Load all available account presets |
| `GET` | `/` | Serve the main application UI |

### Example — Run Pricing

```bash
curl -X POST http://127.0.0.1:8011/run/pricing \
  -H "Content-Type: application/json" \
  -d '{
    "scope": {
      "name": "Nordic Horizon Wealth",
      "jurisdiction": "LU",
      "fund_type": "PE",
      "aum": 820,
      "entities": 4,
      "investors": 85,
      "modules": ["Fund Admin", "AIFM", "Depositary"],
      "is_complex": false,
      "incumbent": true,
      "competitor": false
    }
  }'
```

---

## 🧠 Intelligence Layers

The pricing pipeline executes 7 sequential layers:

| Layer | Name | Type | Purpose |
|---|---|---|---|
| 1 | **Scope Loader** | Data Ingestion | Validates and normalizes input parameters |
| 2 | **Fee Engine** | Rule-based | Computes base fees from rate cards, AUM tiers, and multipliers |
| 3 | **Comparable Retrieval** | Similarity Search | Finds the 4 closest historical mandates |
| 4 | **Win Propensity Optimizer** | ML (XGBoost) | Simulates 31 discount scenarios (0–30%) to maximize expected profit |
| 5 | **Proposal Narrative** | Generative AI | LLM writes internal rationale + client executive summary |
| 6 | **CRM Signal Enrichment** | Data Pipeline | Pulls account health, strategic fit, and pricing playbook |
| 7 | **Governance Router** | Business Rules | Determines required approval level and assigns approvers |

---

## 🤖 Pricing Copilot

The embedded chatbot supports six intent categories:

| Intent | Description | Example |
|---|---|---|
| `COMPARABLE_SEARCH` | Find matching historical mandates | *"Show me all Luxembourg mandates"* |
| `FEE_RECOMMENDATION` | Get a data-backed fee range | *"What fee range for a €500M PE fund?"* |
| `PORTFOLIO_REPRICING` | Identify under-priced mandates | *"Which mandates have the largest fee gap?"* |
| `EXCEPTION_GOVERNANCE` | Analyze RM discount patterns | *"Which RMs are giving the highest discounts?"* |
| `EXECUTIVE_SUMMARY` | Generate portfolio health reports | *"Give me a pricing health summary for EMEA"* |
| `GENERAL_QUESTION` | Conversational Q&A | *"What is the difference between PE and hedge?"* |

---

## 📊 Data Files

### Production Data (`data/New/`)

| File | Records | Description |
|---|---|---|
| `copilot_mandates.csv` | 180+ | Historical mandates with fees, outcomes, complexity scores, and RM assignments |
| `scoping_inputs.csv` | ~10 | Pre-configured deal scenarios for the dropdown presets |
| `cross_tab_signals.csv` | ~30 | CRM signals per account (health, fit, bucket, incumbent status) |
| `accounts.csv` | ~50 | Account registry with new/existing status |
| `pricing_config.json` | 1 | Configurable pricing parameters (rates, tiers, premiums) |

### Agent Mesh Outputs (`data/json/`)

Pre-computed analytical outputs used by earlier POC versions:
- `Targeting_Triage_Output_Final.json` — Account targeting scores
- `Account_Planning_Output_Final.json` — Account plan recommendations
- `Whitespace_Output_Final.json` — Cross-sell opportunity mapping

---

## 🔒 Security Notes

- **`.env` is gitignored** — API keys are never committed to version control
- **LLM Guardrail** — The proposal generator receives only the fee engine's JSON payload; it cannot alter, recompute, or approximate any financial figure
- **No client PII** — The demo dataset uses synthetic fund names and anonymized data
- The `.env.example` file contains only placeholder values

---

## 📖 Documentation

Detailed documentation is available in the `Docs/` directory:

| Document | Description |
|---|---|
| [pricing_engine_overview.md](Docs/pricing_engine_overview.md) | Business-level explanation of both platform pages |
| [IQEQ_AIPricingRec_Spec.md](Docs/IQEQ_AIPricingRec_Spec.md) | AI Pricing Recommendation technical spec |
| [IQEQ_PricingCopilot_Spec.md](Docs/IQEQ_PricingCopilot_Spec.md) | Copilot RAG pipeline spec |
| [Pricing_Engine_POC_Spec_3.md](Docs/Pricing_Engine_POC_Spec_3.md) | POC-3 technical specification |

---

## 📄 License

This project is proprietary to **IQ-EQ Group**. All rights reserved.

---

<p align="center">
  <sub>Built with ❤️ by the IQ-EQ Digital Innovation Team</sub>
</p>
