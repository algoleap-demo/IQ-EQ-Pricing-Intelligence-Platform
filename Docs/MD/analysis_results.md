# IQ-EQ Pricing Engine — Document Analysis & Integration Guide

## Context: What exists today

The current workspace (`d:\iqeq`) runs a **Unified Agent Mesh** with 3 modules:

| Tab | Module | Status | Data |
|-----|--------|--------|------|
| **Who** | Targeting & Triage | ✅ Hardcoded CSV + XGBoost | `data/raw/*.csv` |
| **How** | Account Planning | ✅ Hardcoded CSV + LLM briefs | Reuses targeting data |
| **Where** | Whitespace | ✅ Hardcoded CSV + K-means + LLM | Reuses targeting data |
| **How much** | **Pricing** | ❌ Not built yet | **New schemas required** |

All three existing modules use **hardcoded CSV data** with live ML/LLM processing. The new Pricing tab follows the same spine.

---

## The Three Documents — What Each One Is

### Document Relationship Map

```mermaid
flowchart TB
    subgraph "POC Spec 3 (Master Document)"
        A["6-Layer Pricing Engine<br/>Scoping → Fee Engine → Simulation<br/>→ ML Optimiser → LLM Proposal → Approval"]
    end
    
    subgraph "AI Pricing Rec Spec"
        B["Predictive ML Model<br/>XGBoost → SHAP → LLM Narrative<br/>Predicts fee_bps for new mandates"]
    end
    
    subgraph "Pricing Copilot Spec"
        C["RAG Chat Interface<br/>Vector Search → LLM Reasoning<br/>Natural language Q&A over deal history"]
    end
    
    A -->|"Layer 4 (ML) can use"| B
    A -->|"Layer 5 (LLM) can use"| C
    B -.->|"Share data schemas,<br/>complexity scoring,<br/>embedding index"| C
```

| Document | Purpose | Builds what |
|----------|---------|-------------|
| **Pricing_Engine_POC_Spec_3.docx** | **The master spec**. Defines the 6-layer pricing engine that becomes the 4th tab. Contains the fee engine math, XGBoost win-propensity model, LLM proposal, and approval routing. | The Pricing Tab itself |
| **IQEQ_AIPricingRec_Spec.docx** | A **complementary ML system**. Uses XGBoost regression to predict the optimal fee (in bps) for a new mandate, with SHAP explainability and a narrative. | An advisory "what should we charge?" feature |
| **IQEQ_PricingCopilot_Spec.docx** | A **RAG-powered chat interface**. Lets users ask natural language questions about historical pricing data. | A conversational pricing assistant |

> [!IMPORTANT]
> **POC Spec 3 is the primary build target.** The Recommendation and Copilot specs are **enhancements** that can be integrated into it. You don't build three separate systems — you build the pricing engine (POC Spec 3) and wire in the recommendation model and copilot as features within it.

---

## Question 1: How to integrate the Recommendation System into the Pricing Engine?

The Recommendation System (from `IQEQ_AIPricingRec_Spec.docx`) integrates into **Layer 4 (ML Optimiser)** of the Pricing Engine. Here's how:

### Current POC Spec 3 Layer 4: Win-Propensity Model
- Takes: scope parameters (fund type, AUM, jurisdiction, etc.) + discount level
- Produces: **P(win)** at each discount level → recommends the profit-maximizing discount
- Model: XGBoost **classifier** trained on 900 synthetic win/loss deals
- Output: "At 7% discount, you have a 72% chance of winning, with €48K expected profit"

### AI Pricing Rec adds: Fee-Level Prediction
- Takes: the same scope parameters
- Produces: **Predicted fee range in bps** (e.g., "20–24 bps") + SHAP explanation of why
- Model: XGBoost **regressor** trained on 200 synthetic mandates
- Output: "We recommend 22 bps. Luxembourg domicile adds +2.8 bps, AIFMD adds +1.8 bps"

### Integration point — two models, one flow:

```mermaid
flowchart LR
    subgraph "Layer 1: Scoping"
        S[User inputs scope]
    end
    subgraph "Layer 2: Deterministic Fee Engine"
        F[Compute fee schedule<br/>from rate card]
    end
    subgraph "Layer 4: ML Layer"
        WP["Win-Propensity Model<br/>(POC Spec 3)<br/>P(win) vs discount"]
        FR["Fee Recommendation<br/>(AI Pricing Rec)<br/>Predicted bps range + SHAP"]
    end
    subgraph "Layer 5: LLM"
        N[Narrative combining both]
    end
    
    S --> F --> WP
    S --> FR
    WP --> N
    FR --> N
```

**Practically, the Recommendation system provides a "second opinion":**
1. The **deterministic engine** (Layer 2) says: "Based on the rate card, the fee is €287K/year (12.4 bps)"
2. The **Recommendation model** says: "Based on historical comparable deals, you should charge 20–24 bps"
3. The **Win-Propensity model** (Layer 4) says: "At 7% discount, win probability is 72%"
4. The **LLM** (Layer 5) synthesizes all three into a coherent narrative

> [!TIP]
> For the POC demo, **start with POC Spec 3's Layer 4 only** (win-propensity). The Recommendation model is a Phase 2 enhancement — it needs its own training pipeline, SHAP integration, and Pinecone index. The win-propensity model is already fully specified with scripts.

---

## Question 2: On what basis does the Pricing Recommendation work?

### POC Spec 3's Win-Propensity Model (Primary — build this first)

Works on **"will we win the deal at this price?"**

| Input Factor | How it affects win probability |
|-------------|-------------------------------|
| **Discount level** (0–30%) | Higher discount → higher P(win). Price elasticity: `8.5 × (discount − 0.12)` |
| **Incumbent relationship** (yes/no) | Being the incumbent adds `+1.7` to logit → strong win boost |
| **Competitor present** (yes/no) | Competitor in the deal adds `-1.5` to logit → significant win reduction |
| **AUM size** | Larger funds are slightly harder to win: `-0.45 × (log₁₀(AUM) − 8.3)` |

The model then combines P(win) × Gross Profit at each discount level to find the **profit-maximizing discount band**.

### AI Pricing Rec's Fee Prediction Model (Enhancement — Phase 2)

Works on **"what fee should we charge based on comparable mandates?"**

| Input Factor | Effect on predicted fee (bps) |
|-------------|-------------------------------|
| `fund_type` | PE/HF command higher fees than Debt |
| `domicile` | Luxembourg loads highest (+8 pts complexity) |
| `aum_usd_m` | Log-transformed; larger AUM → volume discount (lower bps) |
| `share_classes` | More share classes → higher complexity → higher fee |
| `regulatory_scope` | Each regulation (AIFMD, FATCA, SFDR, etc.) adds +4 pts complexity |
| `service_count` | More bundled services → higher total but potentially lower per-unit |
| `complexity_score` | The master driver — deterministic weighted sum of all above |
| `has_depositary` / `has_aifmd` / `has_sfdr` | Binary flags for specific high-cost services |

The basis is: **historical comparable mandates** (what IQ-EQ actually charged and won in the past). SHAP explains which factor pushed the fee up or down.

---

## Question 3: Data needed per document

### POC Spec 3 — Pricing Engine (7 CSV schemas)

| Schema | Records | Key Fields | Purpose |
|--------|---------|------------|---------|
| `service_catalog.csv` | 7 rows | `module_id`, `fee_basis`, `default_rate`, `min_annual_fee` | Master list of services |
| `rate_cards.csv` | 140 rows | `jurisdiction × fund_type × module_id`, `base_rate`, `complexity_mult` | Rate per combo |
| `aum_tiers.csv` | 4 rows | `tier_min`, `tier_max`, `bps_multiplier` | AUM volume tapering |
| `cost_model.csv` | 7 rows | `module_id`, `cost_ratio` | Cost as % of fee (for margin) |
| `approval_matrix.csv` | 4 rows | `discount_band`, `margin_floor`, `approval_level`, `approver_role` | Approval routing rules |
| `scoping_inputs.csv` | 4 rows | `prospect`, `jurisdiction`, `fund_type`, `entities`, `investors`, `AUM`, `modules` | Demo scenarios |
| `historical_deals.csv` | **900 rows** | `deal_id`, `jurisdiction`, `fund_type`, `aum_eur`, `list_fee`, `quoted_fee`, `discount`, `competitor`, `incumbent`, `won` | XGBoost training data |

### AI Pricing Rec — Recommendation Model

| Schema | Records | Key Fields | Purpose |
|--------|---------|------------|---------|
| `mandates.csv` | **200 rows** | `fund_type`, `domicile`, `aum_usd_m`, `share_classes`, `reg_count`, `service_count`, `complexity_score`, `fee_bps` | XGBoost regressor training |
| `models/model_p50.pkl` | 1 file | Central fee prediction | Trained XGBoost model |
| `models/model_p15.pkl` | 1 file | Lower bound (15th percentile) | Prediction interval |
| `models/model_p85.pkl` | 1 file | Upper bound (85th percentile) | Prediction interval |
| `models/preprocessor.pkl` | 1 file | Scaler + encoders | Feature preprocessing |
| Pinecone index | 160 vectors | Mandate embeddings (1536-dim) | Comparable mandate retrieval |

### Pricing Copilot — RAG Chat

| Schema | Records | Key Fields | Purpose |
|--------|---------|------------|---------|
| `mandates_scored.csv` | **180 rows** | Same as Rec + `notes`, `loss_reason`, `annual_fee_usd` | Knowledge base for RAG |
| Pinecone index | 180 vectors | Mandate embeddings (1536-dim) | Semantic search |
| PostgreSQL `mandates` table | 180 rows | All fields from schema | Structured queries |

> [!IMPORTANT]
> **Data overlap**: All three documents use similar synthetic mandate data. The Copilot's 180 mandates and the Recommendation's 200 mandates can be **unified into one dataset** (200 rows). The POC Spec 3's 900 historical deals is a **separate, larger** dataset for the win/loss classifier. **Total: 2 datasets to generate.**

---

## Question 4: Where to build the Copilot in the UI?

The Copilot should be built as a **side-panel chat widget within the Pricing tab**, not as a separate page or tab.

### Recommended UI placement:

```
┌──────────────────────────────────────────────────────────────────┐
│  Header: Algoleap · IQ-EQ Intelligence Engine                    │
├──────┬──────────┬───────────┬──────────────────────────────────── │
│ Who  │   How    │   Where   │  How much (Pricing)  [active]      │
├──────┴──────────┴───────────┴──────────────────────────────────── │
│                                                                   │
│  ┌── Left Panel ────────┐  ┌── Right Panel ─────────────────┐   │
│  │  01 Scoping           │  │  02·03 Fee Schedule            │   │
│  │  - Fund type          │  │  - Line items + KPIs           │   │
│  │  - AUM, entities      │  │  - Benchmark band              │   │
│  │  - Service modules    │  │  - Comparable deals            │   │
│  │  - Rate card (edit)   │  │                                │   │
│  │                       │  │  04 Win-Propensity Optimiser   │   │
│  │                       │  │  - Discount vs Profit chart    │   │
│  │                       │  │  - AI Reasoning narrative      │   │
│  │                       │  │                                │   │
│  │                       │  │  05 Client Proposal            │   │
│  │                       │  │  06 Approval Routing           │   │
│  └───────────────────────┘  └────────────────────────────────┘   │
│                                                                   │
│  ┌── Copilot Chat (collapsible drawer / floating panel) ──────┐  │
│  │  💬 "What did we charge for similar LU PE funds at €500M?" │  │
│  │  > Based on 5 comparable mandates, fees ranged 18-24 bps...│  │
│  │  > [Comparable mandates: LU-PE-0142, LU-PE-0089, ...]     │  │
│  │  _____________________________________________ [Send]      │  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

### Three options (by priority):

| Option | Where | Best for |
|--------|-------|----------|
| **A. Floating chat drawer** (recommended) | Bottom-right of the Pricing tab, expandable/collapsible | Quick questions while pricing — doesn't leave the page |
| **B. Dedicated sub-section** | Below the Approval card (step 06) in the right column | Always visible, more prominent |
| **C. Separate tab** | 5th tab: "Copilot" alongside Who/How/Where/How much | Full-page experience, but loses context of the current deal |

> [!TIP]
> **Option A is recommended** because the Copilot's main value is answering questions *while the user is actively pricing*. The user scopes a deal, sees the fee schedule, and asks: "Show me all similar deals we won below 20 bps." That context-switching should be instant.

### Copilot query types to support:

| Query Type | Example | Response |
|------------|---------|----------|
| Fee recommendation | "What should we charge for a LU PE fund at €500M?" | Fee range + confidence + comparable deals |
| Comparable search | "Show me PE mandates in LU above €300M below 20bps" | Filterable table of matching deals |
| Portfolio repricing | "Which mandates in our book are most under-priced?" | Ranked list with gap analysis |
| Exception governance | "Which RMs have the highest average discount?" | RM discount league table |
| Executive summary | "Pricing health summary for EMEA" | 3-4 paragraph narrative |

---

## Question 5: What should be hardcoded vs data-driven?

### ✅ HARDCODED (deterministic, rule-based — same as existing tabs)

| Component | What | Why hardcoded |
|-----------|------|---------------|
| **Service catalog** (7 services) | Fund Admin, AIFM, Depositary, Middle Office, Transfer Agency, ESG, Onboarding | These are IQ-EQ's actual service offerings — fixed menu |
| **Fee basis types** | `bps_aum`, `per_entity`, `per_investor`, `fixed_annual`, `per_txn`, `setup` | Business logic — how each service is billed |
| **Rate card** (jurisdiction × fund_type × module) | LU/NL/FR/IT × PE/Infra/RE/Debt/Hedge × 7 modules = 140 rates | Deterministic math — same inputs → same fee |
| **AUM tier multipliers** | 4 tiers: 0–100M (1.00), 100–500M (0.85), 500M–1B (0.70), 1B+ (0.55) | Volume discount tiers — business rule |
| **Complexity multiplier** | 1.35× for "complex" mandates | Business rule |
| **Jurisdiction premiums** | LU: 1.00, NL: 0.95, FR: 1.08, IT: 1.12 | Market pricing convention |
| **Fund type premiums** | PE: 1.15, Infra: 1.10, RE: 1.05, Debt: 1.00, Hedge: 1.25 | Market pricing convention |
| **Approval matrix** | 0–10% → Auto, 10–20% → L1, 20–30% → L2, 30%+ → L3 | Governance rules |
| **Cost ratios** (per module) | Fund Admin: 0.55, AIFM: 0.45, etc. | Cost model for margin calculation |
| **Demo scenarios** (4 prospects) | Lux PE Fund, Holland Infra, Paris RE, Milano Debt | Pre-built demo data |
| **Cross-tab signals** (for existing clients) | Propensity, confidence, bucket, held modules | Pre-filled from earlier tabs — hardcoded in demo |
| **Benchmark band** | 5–25 bps market range, 5–15 bps typical | Documented external assumption |

### 🔄 DATA-DRIVEN (ML/AI-powered — must compute dynamically)

| Component | What | How it works |
|-----------|------|-------------|
| **Fee schedule computation** | Layer 2: Given scope inputs → calculate fee per module | Deterministic function `compute_fee()` — rules-based but **recalculates live** as user changes inputs |
| **Win-propensity model** | Layer 4: P(win) at each discount level | **XGBoost classifier** trained on `historical_deals.csv` (900 records). Must train model and run inference live |
| **Optimal discount recommendation** | Layer 4: The discount that maximises expected profit | Grid search over 0–30% discount, combining P(win) × profit at each level |
| **Comparable deals lookup** | "Deals like this one from our own book" | Filter `historical_deals.csv` by jurisdiction + fund_type + AUM range |
| **AI Reasoning narrative** | Layer 5: Inline explanation of why a discount is recommended | **LLM** (Claude/GPT) reasoning over computed figures — the LLM never invents a number |
| **Client proposal generation** | Layer 5: Full client-ready fee proposal document | **LLM** generates prose from the fee schedule JSON |
| **Approval routing** | Layer 6: Which approver based on discount + margin | Deterministic lookup against `approval_matrix` but **reacts to** the ML-recommended discount |
| **Fee Recommendation** (Phase 2) | Predicted bps range for a new mandate | **XGBoost regressor** (200 mandates) + **SHAP** explainability |
| **Copilot responses** (Phase 2) | Natural language answers about pricing history | **RAG**: Vector search (Pinecone) → context assembly → **LLM** response |

### Summary diagram:

```mermaid
flowchart TB
    subgraph "HARDCODED (CSV/Constants)"
        H1[Service Catalog - 7 services]
        H2[Rate Cards - 140 combos]
        H3[AUM Tiers - 4 bands]
        H4[Approval Matrix - 4 levels]
        H5[Cost Model - 7 ratios]
        H6[Demo Scenarios - 4 prospects]
        H7[Cross-tab signals - existing clients]
        H8[Benchmark Band - 5-25 bps]
    end
    
    subgraph "DATA-DRIVEN (Compute/ML/LLM)"
        D1["Fee Engine (deterministic math)"]
        D2["Win-Propensity (XGBoost classifier)"]
        D3["Discount Optimiser (grid search)"]
        D4["Comparable Deals (filtered lookup)"]
        D5["AI Reasoning (LLM narrative)"]
        D6["Client Proposal (LLM generation)"]
        D7["Approval Router (rule engine)"]
    end
    
    subgraph "PHASE 2 Enhancements"
        P1["Fee Recommendation (XGBoost regressor + SHAP)"]
        P2["Copilot (RAG + LLM chat)"]
    end
    
    H1 & H2 & H3 --> D1
    H5 --> D2
    D1 --> D3
    D2 --> D3
    D3 --> D4
    D3 --> D5
    D5 --> D6
    D3 --> D7
    H4 --> D7
```

---

## Build Priority Recommendation

| Priority | What to build | From which doc | Effort |
|----------|---------------|----------------|--------|
| **P0** | Data generation (7 CSV schemas + 900 historical deals) | POC Spec 3 §4.1 | 1 day |
| **P0** | Deterministic fee engine (`compute_fee()`) | POC Spec 3 §4.2 | 1 day |
| **P0** | XGBoost win-propensity model + optimizer | POC Spec 3 §4.3 | 1 day |
| **P0** | LLM proposal layer (reasoning + client narrative) | POC Spec 3 §5 | 1 day |
| **P0** | Pricing tab UI (integrate with existing app shell) | POC Spec 3 + HTML Mockup | 2 days |
| **P1** | Fee Recommendation ML model (regressor + SHAP) | AI Pricing Rec Spec | 3-4 days |
| **P2** | Copilot RAG chat (embeddings + Pinecone + chat UI) | Pricing Copilot Spec | 3-4 days |

> [!NOTE]
> **P0 items** give you a complete, demo-ready pricing tab within the existing engine — matching the HTML mockup. **P1** adds the "what should we charge?" advisory feature. **P2** adds the conversational interface. Each phase is independently valuable.
