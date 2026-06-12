# IQ-EQ Pricing Intelligence Platform — Business Overview

> **Document Classification:** Internal — Business & Strategy  
> **Platform:** IQ-EQ Pricing Intelligence Engine (POC-4)  
> **Audience:** Business stakeholders, commercial leadership, relationship managers, and deal teams

---

## Table of Contents

1. [Platform Overview](#1-platform-overview)
2. [Page 1 — Pricing Engine](#2-page-1--pricing-engine)
   - [2.1 Left Sidebar — Scoping Panel](#21-left-sidebar--scoping-panel)
   - [2.2 Main Panel — Pricing Intelligence Dashboard](#22-main-panel--pricing-intelligence-dashboard)
   - [2.3 Right Panel — Agent Mesh & Diagnostics](#23-right-panel--agent-mesh--diagnostics)
   - [2.4 Pricing Copilot (Chatbot)](#24-pricing-copilot-chatbot)
3. [Page 2 — Proposal & Approval](#3-page-2--proposal--approval)
   - [3.1 Left Sidebar — Proposal Settings](#31-left-sidebar--proposal-settings)
   - [3.2 Main Panel — Document Workspace](#32-main-panel--document-workspace)
   - [3.3 Right Panel — Governance Routing](#33-right-panel--governance-routing)
4. [End-to-End Workflow](#4-end-to-end-workflow)
5. [Data Sources & Intelligence Layers](#5-data-sources--intelligence-layers)
6. [Glossary of Key Terms](#6-glossary-of-key-terms)

---

## 1. Platform Overview

The **IQ-EQ Pricing Intelligence Platform** is a next-generation commercial decision-support tool built to transform how IQ-EQ prices fund administration mandates. It replaces manual spreadsheet-based pricing with an automated, data-driven pipeline that combines **rule-based fee calculation**, **machine-learning-powered discount optimization**, and **LLM-generated client proposals** — all within a single, auditable interface.

### What Problem Does It Solve?

| Traditional Approach | Pricing Intelligence Platform |
|---|---|
| Relationship managers price deals manually using spreadsheets | Automated fee engine computes fees in real time based on configurable rules |
| Discounts are negotiated on gut feel | ML model simulates 31 discount scenarios and recommends the profit-maximizing discount |
| No visibility into comparable deals | System retrieves the 4 most similar historical mandates automatically |
| Proposals are created from scratch in Word | LLM generates a client-ready proposal document with one click |
| Approval routing is manual via email | Governance rules automatically route proposals to the correct approver level |
| No portfolio-level pricing health visibility | Copilot chatbot can analyze 180+ historical mandates on demand |

### The Two Core Pages

The platform is organized into **two tabs**, each representing a distinct phase of the pricing lifecycle:

1. **Pricing Engine** — Where the deal team configures mandate parameters and the system generates an optimized fee recommendation
2. **Proposal & Approval** — Where the system drafts a client-facing proposal document and routes it through governance approval

---

## 2. Page 1 — Pricing Engine

The Pricing Engine is the **analytical core** of the platform. It is where a Relationship Manager (RM) or Pricing Analyst inputs the characteristics of a new or existing mandate, and the system returns a complete pricing recommendation backed by data, models, and comparable deal intelligence.

### 2.1 Left Sidebar — Scoping Panel

> **Purpose:** Capture all relevant deal parameters that drive fee calculation.

The left sidebar contains all the input controls that define the **scope** of a mandate. These are the variables that feed into every downstream calculation.

#### Scenario Presets (Account Selection)

At the top of the sidebar is a **scenario preset dropdown** that lists all accounts loaded from IQ-EQ's scoping database. When a user selects a preset:

- All form fields are **auto-populated** with the account's real data (jurisdiction, fund type, AUM, entities, investors, NAV frequency, selected services, complexity flag)
- A **metadata card** appears showing key account intelligence pulled from the Account Engine, including:
  - **Account Status** — Whether the account is new business or an existing client
  - **Client Tenure** — How long the client relationship has been active (e.g., "3 yrs")
  - **Onboarding Speed** — Historical onboarding performance category (Fast / Standard / Slow)
  - **Incumbent Status** — Whether IQ-EQ is the current service provider
  - **Account Health Score** — A 0–1 score reflecting the overall health of the client relationship
  - **CRM Bucket** — The strategic segmentation bucket (A through D)
  - **Propensity Score** — Pre-calculated probability of winning the deal
  - **Confidence Level** — The statistical confidence behind the propensity score
  - **Pricing Playbook** — A recommended commercial strategy (e.g., "anchor-and-expand", "tactical-retention")

This metadata card gives the RM **immediate strategic context** before they even begin configuring pricing.

#### Core Input Fields

| Field | Description | Business Impact |
|---|---|---|
| **Jurisdiction** | The legal domicile of the fund (Luxembourg, Netherlands, France, Italy) | Drives jurisdiction-specific regulatory premiums |
| **Fund Type** | The asset class category (PE, Infrastructure, Real Estate, Debt, Hedge) | Drives fund-type complexity premiums |
| **Complexity** | Whether the fund structure is standard or complex (e.g., multi-SPV, parallel funds) | Triggers a 35% complexity multiplier on all service fees |
| **AUM (€M)** | The total assets under management in millions of euros | Core driver of BPS-based fee calculations; also triggers volume discount tiers |
| **Entities** | The number of legal entities in the fund structure | Scales operational cost and service scope |
| **Investors (LPs)** | The number of limited partners / investors | Drives per-investor service fees (e.g., Transfer Agency) |
| **NAV Frequency** | How often the fund's Net Asset Value is calculated (Monthly, Quarterly, Annual) | Influences operational workload assumptions |

#### Service Module Selection

The RM selects which IQ-EQ services the client requires. Each service module has its own fee calculation methodology:

| Service Module | Fee Basis | Description |
|---|---|---|
| **Fund Administration** | BPS on AUM | Core fund accounting, financial reporting, and NAV calculation |
| **AIFM (ManCo)** | BPS on AUM | Alternative Investment Fund Manager services under AIFMD |
| **Depositary** | BPS on AUM | Asset safekeeping and oversight as required by regulation |
| **Middle Office** | Fixed Annual | Trade processing, reconciliation, and operational support |
| **Transfer Agency** | Per Investor | Investor onboarding, AML/KYC, subscription/redemption processing |
| **ESG Reporting** | Fixed Annual | Environmental, Social, and Governance data collection and reporting |
| **Onboarding** | One-time Setup | Initial project management, migration, and system setup |

#### Competitive Context Toggles

Two critical boolean toggles that directly influence the ML model's win probability predictions:

- **Incumbent** — Is IQ-EQ the current service provider? (Incumbents statistically have higher win rates)
- **Competitor Present** — Is there a competing bid from another administrator? (Competitor presence reduces win probability)

#### Interactive Discount Slider

A **0–30% discount slider** allows the RM to manually explore how different discount levels affect the commercial outcome. As the slider moves:

- The **recommended fee** recalculates in real time
- The **win probability** updates dynamically
- The **blended margin** adjusts to show profitability impact
- The fee output card in the main panel refreshes instantly

> **Key Business Insight:** The slider is pre-set to the ML-recommended optimal discount, but the RM retains full control to override it based on relationship context that the model cannot see.

---

### 2.2 Main Panel — Pricing Intelligence Dashboard

> **Purpose:** Display the complete pricing recommendation with supporting intelligence.

When the user clicks **"Run Pricing Simulation"** (or selects a scenario preset), the system executes a multi-agent pipeline and populates the main panel with results.

#### Fee Output Card (Hero Metrics)

The top of the main panel shows four key pricing metrics at a glance:

| Metric | What It Means |
|---|---|
| **Recommended Fee** | The total annual recurring fee in EUR after applying the recommended discount |
| **Effective BPS** | The fee expressed in basis points relative to AUM — the industry-standard unit |
| **Win Probability** | The ML-predicted likelihood of winning the deal at the recommended discount level |
| **Blended Margin** | The gross margin percentage across all selected service modules after costs |

These four numbers are the **primary decision points** for any pricing conversation.

#### Fee Breakdown Table

Below the hero metrics, a detailed table shows the **per-service fee schedule**:

- Each selected service module is listed with its individual annual fee
- Costs and margins are calculated per module
- The **global multiplier** (combining AUM tier, jurisdiction premium, fund type premium, and complexity) is shown for transparency
- A **total row** summarizes the aggregate commercial position

> **Why This Matters:** This breakdown allows the deal team to see exactly where margin is being generated and where it is thin. It also serves as the data source for the client-facing proposal document generated in Tab 2.

#### Comparable Deals Section

The platform automatically retrieves the **4 most similar historical mandates** from IQ-EQ's deal database (180+ mandates). Similarity is calculated across four dimensions:

1. **Fund Type Match** — Same asset class gets the highest score
2. **Domicile Match** — Same jurisdiction adds scoring weight
3. **AUM Proximity** — Deals with similar AUM are scored higher
4. **Service Bundle Similarity** — Mandates with similar service scope rank higher

Each comparable is displayed as a card showing:
- Fund name and metadata (type · domicile · AUM)
- Historical fee in BPS
- Discount applied
- **Win/Loss outcome** — colour-coded green (Won) or red (Lost)

> **Business Value:** Comparables give the RM an evidence-based anchor. Rather than pricing in a vacuum, they can say: *"Three comparable PE mandates in Luxembourg were priced between 18 and 20 bps — our recommendation of 19.2 bps is consistent with the market."*

#### SHAP Price Drivers (Explainability)

The system computes **SHAP (SHapley Additive exPlanations) values** that quantify how much each factor contributed to the final price. These are displayed as a waterfall-style chart:

- **Positive bars** (green) = factors that push the price upward (e.g., domicile premium, complexity multiplier)
- **Negative bars** (red) = factors that pull the price downward (e.g., AUM volume discount)

When an XGBoost model is available, SHAP values are computed directly from the trained model. Otherwise, a heuristic approximation is used.

> **Business Value:** Explainability is critical for governance. When a pricing committee asks "Why is this deal priced at 19 bps?", the SHAP chart provides a data-driven answer rather than a subjective justification.

#### CRM Signal Integration

The platform pulls real-time signals from the CRM system and displays them in a structured panel:

| Signal | Description |
|---|---|
| **Account Health** | A 0–1 score reflecting the overall relationship health |
| **Strategic Fit** | How well the mandate aligns with IQ-EQ's strategic priorities |
| **Next Best Action** | Recommended commercial action (e.g., "upsell", "retain", "new") |
| **Client Bucket** | Strategic segmentation (A = anchor client, B = nurture, C = renegotiate, D = tactical) |
| **Confidence** | How confident the CRM model is in its recommendations |

> **Business Value:** CRM signals prevent pricing decisions from being made in isolation. An RM pricing a deal for a strategically important anchor client (Bucket A) will behave differently than when pricing for a tactical retention (Bucket D).

---

### 2.3 Right Panel — Agent Mesh & Diagnostics

> **Purpose:** Provide full transparency into the AI pipeline's execution.

The right panel displays the **Pricing Agent Mesh** — a real-time log of every computational step the system performed:

1. **Layer 1 — Scope Loader** → Ingested input parameters
2. **Layer 2 — Fee Engine** → Calculated base fees using deterministic rules
3. **Layer 3 — Comparable Retrieval** → Found the 4 closest historical deals
4. **Layer 4 — Win Propensity Optimizer** → Simulated 31 discount scenarios (0% to 30%) and identified the profit-maximizing discount
5. **Layer 5 — LLM Narrative** → Generated commercial rationale and client executive summary
6. **Layer 6 — CRM Signal Enrichment** → Pulled account health and strategic fit data
7. **Layer 7 — Governance Router** → Identified the required approval level and assigned approvers

Each layer shows its status (✓ completed), execution time, and key outputs.

> **Business Value:** The agent mesh creates a **full audit trail**. For regulatory compliance and internal governance, every pricing decision can be traced back through the exact sequence of computations that produced it.

---

### 2.4 Pricing Copilot (Chatbot)

> **Purpose:** Enable natural-language queries against the historical mandate database.

A floating chatbot icon in the bottom-right corner opens the **Pricing Copilot** — an AI-powered assistant that can answer questions about IQ-EQ's pricing history.

#### What Can It Do?

The Copilot uses a **RAG (Retrieval-Augmented Generation)** architecture with six intent categories:

| Intent Category | Example Question | What It Does |
|---|---|---|
| **Comparable Search** | *"Find comparable mandates priced between 15 and 25 bps"* | Searches the mandate database using semantic similarity and returns matching deals in a structured table |
| **Fee Recommendation** | *"Which mandates are most similar to a Cayman hedge fund?"* | Retrieves comparable deals and generates a fee range recommendation with confidence score |
| **Portfolio Repricing** | *"Show me under-priced mandates in the Luxembourg book"* | Analyzes the entire portfolio, computes expected fees vs. actual fees, and ranks mandates by repricing priority |
| **Exception Governance** | *"Which RMs are giving the highest discounts?"* | Aggregates relationship manager performance metrics and flags governance exceptions |
| **Executive Summary** | *"Give me a pricing health summary for EMEA"* | Generates a structured executive report with portfolio metrics, risks, and recommendations |
| **General Question** | *"How do you calculate pricing recommendations?"* | Answers conceptual questions about pricing methodology, platform capabilities, or fund administration terminology |

#### Pre-Built Suggestion Buttons

The chatbot includes quick-action buttons for common queries:
- Compare 15-25 bps
- Cayman Hedge Sim
- AIFMD & FATCA
- Top 10 AUM
- 3+ Share Classes
- Lux Mandates
- PE vs Hedge Fund
- Pricing Methodology
- Mandate Pricing Explained

> **Business Value:** The Copilot eliminates the need to manually search through spreadsheets or CRM reports. A Pricing Director preparing for a committee meeting can instantly get portfolio health metrics, identify under-priced accounts, and find comparable deals — all through natural language.

---

## 3. Page 2 — Proposal & Approval

The Proposal & Approval tab is the **governance and document generation** layer of the platform. It transforms the raw pricing outputs from Tab 1 into a polished, client-ready fee proposal document while simultaneously routing the deal through the appropriate approval workflow.

### 3.1 Left Sidebar — Proposal Settings

> **Purpose:** Configure the document metadata and trigger generation.

#### Document Configuration Fields

| Field | Description |
|---|---|
| **Prospect Name** | The client's name as it will appear on the proposal document (auto-populated from Tab 1) |
| **Prepared By** | The relationship manager's name |
| **Date** | The proposal date (defaults to today) |

#### LLM Generation Parameters

A transparency panel shows the LLM configuration used for narrative generation:

| Parameter | Value | Purpose |
|---|---|---|
| **Model** | Claude Sonnet 4.6 (Azure OpenAI) | The language model generating the proposal narrative |
| **Temperature** | 0.2 | Low temperature ensures consistent, professional outputs |
| **Max Tokens** | 1,200 | Limits response length for focused, concise narratives |
| **Guardrail** | Active ✅ | The LLM receives only the fee engine's JSON payload — **it cannot alter, recompute, or approximate any number** |

> [!IMPORTANT]
> **The Guardrail is a critical design principle.** The LLM is used only for narrative prose — it wraps human-readable context around numbers that were computed deterministically by the fee engine. This ensures that every figure in the proposal is traceable to a rule-based calculation, not an AI hallucination.

#### Action Buttons

- **⬡ Generate Proposal** — Invokes the LLM to generate both the internal commercial rationale and the client-facing executive summary
- **↓ Download PDF** — Exports the proposal as a branded PDF document with IQ-EQ logo and formatting
- **↓ Download DOCX** — Exports in Word format for further editing
- **→ Push to CRM** — Syncs the proposal and pricing data back to the CRM system

---

### 3.2 Main Panel — Document Workspace

> **Purpose:** Display the LLM-generated content and the client-ready proposal.

The main panel is divided into two sections:

#### Section 1: Inline LLM Reasoning

This section shows the **internal commercial rationale** — a concise explanation generated by the LLM that is intended for the deal team only (not shared with the client).

Example output:
> *"Recommended discount of 8% optimizes expected profit by maintaining a 79% win probability for Nordic Horizon Wealth (PE fund, Luxembourg). The blended margin of 47.7% exceeds our commercial floor of 40%. Standard pricing template applied without structure complexity premiums."*

Alongside the reasoning, four **signal chips** display key deal metrics:
- **Incumbent**: yes/no
- **Competitor**: yes/no
- **Win Probability**: percentage
- **Margin**: percentage

> **Business Value:** The internal rationale gives the deal team a ready-made justification for the pricing decision that can be used in pricing committee meetings, deal reviews, and governance audits.

#### Section 2: Client-Ready Proposal Document

Below the internal reasoning, the system renders a **fully formatted proposal document** styled as a professional IQ-EQ document. This includes:

1. **Document Header**
   - IQ-EQ brand logo
   - Document title: *"Fee Proposal — [Client Name]"*
   - Subtitle: *"Prepared by [RM Name] · [Date] · Privileged & Confidential"*
   - Status badge: *"Draft — Pending Approval"*
   - Guardrail badge: *"Guardrail Active"*

2. **Section 1: Executive Summary**
   - An LLM-generated, client-facing narrative that describes the proposed service framework
   - Highlights the tailored approach, scope of services, and the proposed annual recurring fee
   - Maintains a warm, professional tone appropriate for external communication

3. **Section 2: Proposed Fee Schedule**
   - A clean, formatted table listing each service module and its annual fee in EUR
   - A total row showing the aggregate annual recurring fee
   - A guardrail disclosure note: *"All figures above were produced by the deterministic fee engine. This narrative was generated by Claude Sonnet 4.6 and may only describe these numbers — it cannot alter, recompute, or approximate any fee, percentage, or monetary figure."*

> **Business Value:** The proposal document saves the RM hours of manual work. Instead of creating a Word document from scratch, formatting tables, and writing justification text, they click one button and get a polished, governance-compliant proposal ready for client distribution.

#### Toolbar Actions

The document toolbar provides:
- **Download PDF** button — generates a branded PDF with the IQ-EQ logo
- **Draft — Pending Approval** status tag — indicates the document needs governance sign-off before client delivery
- **Guardrail Active** badge — confirms that the AI guardrail is enforced

---

### 3.3 Right Panel — Governance Routing

> **Purpose:** Automate the deal approval workflow based on discount and margin thresholds.

The right panel displays the **Governance Routing** workflow — a three-tier approval cascade that automatically activates based on the commercial profile of the deal.

#### Approval Levels

| Step | Level | Trigger Condition | Who Approves |
|---|---|---|---|
| **Step 1** | Autopilot Auto-Approval | Discount < 10% **AND** Blended margin ≥ 45% | System auto-approves; no human intervention required |
| **Step 2** | Level 1 — Pricing Manager | Discount 10%–20% **OR** Margin between 40%–45% | Assigned L1 Approver (e.g., regional pricing manager) |
| **Step 3** | Level 2 — Regional Commercial Head | Discount > 20% **OR** Margin below 40% | Assigned L2 Approver + CFO escalation |

#### How Approvers Are Assigned

Approvers are not randomly assigned — the system looks up the appropriate approver from the mandate database based on:

1. **Account ID** — If the account has a pre-assigned approver chain
2. **Jurisdiction + Fund Type** — Matches the deal to the nearest comparable mandate and inherits its approver chain
3. **Fallback Defaults** — If no match is found, default approvers are assigned

The assigned approvers (L1, L2, and CFO) are displayed dynamically in the governance panel.

> **Business Value:** Automated governance routing ensures that:
> - **Low-risk deals** (small discounts, healthy margins) flow through without bottlenecks
> - **Medium-risk deals** get reviewed by a pricing manager before going to the client
> - **High-risk deals** (aggressive discounts, thin margins) require senior commercial leadership sign-off
>
> This eliminates the risk of an RM sending a heavily discounted proposal without appropriate oversight, while also avoiding unnecessary delays on standard-priced deals.

---

## 4. End-to-End Workflow

Here is the complete workflow from deal intake to client proposal delivery:

```
Step 1: RM selects an account or enters new deal parameters
        ↓
Step 2: System auto-populates metadata card with CRM intelligence
        ↓
Step 3: RM clicks "Run Pricing Simulation"
        ↓
Step 4: Fee Engine computes base fees using deterministic rules
        ↓
Step 5: ML Model simulates 31 discount scenarios (0-30%)
        → Identifies profit-maximizing discount
        → Computes win probability curve
        ↓
Step 6: System retrieves 4 most comparable historical deals
        ↓
Step 7: SHAP explainer generates price driver attribution
        ↓
Step 8: CRM signals are pulled (health, fit, bucket, playbook)
        ↓
Step 9: Governance router determines required approval level
        ↓
Step 10: RM reviews results and adjusts discount if needed
        ↓
Step 11: RM navigates to Proposal & Approval tab
        ↓
Step 12: RM configures proposal settings (name, RM, date)
        ↓
Step 13: RM clicks "Generate Proposal"
        → LLM generates internal rationale
        → LLM generates client executive summary
        ↓
Step 14: Proposal document is rendered with fee schedule
        ↓
Step 15: Governance panel shows required approval steps
        ↓
Step 16: RM downloads PDF and routes for approval
        ↓
Step 17: Approved proposal is delivered to client
```

---

## 5. Data Sources & Intelligence Layers

The platform draws from multiple data sources and computational layers:

### Data Sources

| Source | File | What It Contains |
|---|---|---|
| **Scoping Inputs** | `scoping_inputs.csv` | Pre-configured deal parameters for existing accounts |
| **Historical Mandates** | `copilot_mandates.csv` | 180+ historical mandates with fees, outcomes, and characteristics |
| **CRM Signals** | `cross_tab_signals.csv` | Account health, strategic fit, incumbent status, and bucket segmentation |
| **Accounts** | `accounts.csv` | Account status (new vs. existing) |
| **Pricing Config** | `pricing_config.json` | Configurable fee rates, AUM tiers, premiums, and cost ratios |

### Intelligence Layers

| Layer | Type | Technology | Purpose |
|---|---|---|---|
| **Fee Engine** | Deterministic / Rule-based | Python (custom rules) | Computes base fees from configurable rate cards, AUM tiers, and multipliers |
| **Win Propensity Model** | Machine Learning | XGBoost (trained on historical win/loss data) | Predicts win probability at each discount level |
| **SHAP Explainer** | Explainable AI | SHAP (TreeExplainer) | Attributes price contributions to individual factors |
| **Comparable Retrieval** | Information Retrieval | Similarity scoring (multi-dimensional) | Finds the most similar historical deals |
| **Proposal Generator** | Generative AI | Azure OpenAI (GPT / Claude) | Writes narrative text for internal rationale and client proposals |
| **Pricing Copilot** | RAG Pipeline | Intent Classification + Vector Search + LLM | Answers natural-language queries about pricing data |
| **CRM Integration** | Data Pipeline | CSV-based signal lookup | Enriches pricing decisions with relationship intelligence |

---

## 6. Glossary of Key Terms

| Term | Definition |
|---|---|
| **BPS (Basis Points)** | One hundredth of a percentage point (1 bps = 0.01%). The standard unit for expressing fund administration fees relative to AUM |
| **AUM** | Assets Under Management — the total market value of assets administered |
| **Blended Margin** | The weighted average profit margin across all service modules for a mandate |
| **Win Probability** | The ML-predicted likelihood (0–100%) that the client will accept the proposed pricing |
| **SHAP Values** | A game-theory-based method for explaining how much each input factor contributed to the model's prediction |
| **NAV** | Net Asset Value — the per-unit value of a fund, calculated at defined intervals |
| **AIFMD** | Alternative Investment Fund Managers Directive — EU regulation requiring fund managers to appoint a ManCo and Depositary |
| **SCSp** | Société en Commandite Spéciale — a Luxembourg limited partnership structure commonly used for PE funds |
| **Incumbent** | Whether IQ-EQ is the current service provider for the account (vs. a competitive pitch) |
| **Complexity Multiplier** | A 1.35x markup applied to all service fees when the fund structure is flagged as complex |
| **Guardrail** | A design constraint ensuring the LLM can only describe numbers produced by the deterministic fee engine — it cannot generate, alter, or approximate any financial figure |
| **Governance Routing** | The automated workflow that determines which approval level is required based on discount and margin thresholds |
| **RAG** | Retrieval-Augmented Generation — an AI architecture that retrieves relevant data before generating a response, ensuring factual grounding |
| **CRM Bucket** | A strategic client segmentation (A–D) that informs the recommended pricing playbook |

---

> [!NOTE]
> This document describes the platform as of the POC-4 milestone. Features may evolve as the platform moves from proof-of-concept into production deployment.
