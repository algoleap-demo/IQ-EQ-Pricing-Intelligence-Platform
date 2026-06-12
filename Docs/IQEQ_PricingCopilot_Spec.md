**algoleap**

**Pricing Intelligence Copilot**

_Product Specification & Intern Build Guide_

IQ-EQ Mandate Pricing Intelligence · June 2026

_Privileged & Confidential_

# **1\. Purpose & Vision**

This document is the complete specification and step-by-step build guide for the IQ-EQ Pricing Intelligence Copilot — an AI-powered tool that allows relationship managers, deal desk staff, and leadership to query IQ-EQ's historical mandate pricing data using plain English and receive grounded, explainable recommendations.

**Why this exists**

IQ-EQ prices bespoke mandates. Each deal — fund type, domicile, AUM, regulatory obligations, service scope — is structurally different. Pricing knowledge today lives in spreadsheets and senior heads. When those people leave, the knowledge leaves. This copilot encodes that institutional memory and makes it queryable by anyone, anywhere, in seconds.

## **1.1 What the copilot does**

- Accepts natural language questions about historical mandate pricing
- Retrieves the most comparable historical mandates using vector similarity search
- Returns a recommended fee range with confidence score and complexity breakdown
- Explains why — which factors drive the fee up or down (SHAP-style)
- Answers portfolio questions: which mandates are under-priced? which are up for renewal?
- Generates executive pricing summaries on demand

## **1.2 What it does NOT do**

- It does not replace the relationship manager's judgment — it informs it
- It does not connect to live external market data (v1 scope)
- It does not automatically update fees — all pricing changes require human approval

# **2\. System Architecture**

## **2.1 High-level architecture**

The copilot has four layers. Each layer is independent and can be built and tested separately.

| **Layer** | **What it does** | **Technologies** |
| --- | --- | --- |
| Layer 1 — Data | Ingests, cleans and structures historical mandate data | Python · dbt · PostgreSQL / Snowflake |
| Layer 2 — Vector store | Embeds mandate records for semantic similarity search | OpenAI embeddings · Pinecone / pgvector |
| Layer 3 — LLM reasoning | Routes queries, retrieves context, generates responses | Claude / GPT-4o · LangChain / LlamaIndex |
| Layer 4 — UI | Chat interface and dashboard for end users | React · FastAPI · Power BI (optional) |

## **2.2 Data flow**

- User types a question in the chat UI
- The query is routed to an intent classifier — pricing query, portfolio query, or summary request
- A vector similarity search retrieves the top-N comparable mandates from the knowledge base
- Those mandate records are injected as context into the LLM prompt
- The LLM generates a grounded, cited response using only the retrieved context (RAG pattern)
- The response is returned to the UI with source citations and confidence indicators

**RAG — why it matters**

RAG (Retrieval-Augmented Generation) means the LLM never guesses. Every response is grounded in IQ-EQ's actual mandate history. If no comparable mandates exist, the system says so. This is what makes the output trustworthy and auditable — not general AI knowledge.

# **3\. Data Schema — The Mandate Knowledge Base**

## **3.1 Core mandate record**

Each mandate in the knowledge base requires the following fields. Fields marked Required must be present for the record to be useful; Recommended fields improve recommendation quality significantly.

| **Field** | **Description** | **Required / Recommended** |
| --- | --- | --- |
| mandate_id | Unique identifier for the mandate | Required |
| fund_name | Fund name (can be anonymised for privacy) | Required |
| fund_type | PE / PD / RE / HF / Infrastructure / Other | Required |
| domicile | Luxembourg / Cayman / Ireland / Jersey / etc. | Required |
| aum_usd | Target AUM in USD at time of mandate | Required |
| share_classes | Number of share classes | Required |
| investor_base | Institutional EU / Institutional US / Global / Family Office | Required |
| fee_bps | Agreed fee in basis points | Required |
| outcome | Won / Lost / Pending | Required |
| mandate_date | Date mandate was signed or lost | Required |
| regulatory_scope | Comma-separated list: AIFMD, FATCA, MiFID II, SFDR-8, SFDR-9, DORA | Required |
| services | Comma-separated: Fund admin, Depositary, AIFM, Investor reporting, Tax | Required |
| currency_count | Number of reporting currencies | Recommended |
| complexity_score | Pre-computed complexity score 1–100 (see Section 4) | Recommended |
| annual_fee_usd | Fee in USD at AUM (fee_bps / 10000 \* aum_usd) | Recommended |
| rm_name | Relationship manager (anonymise in prod) | Recommended |
| loss_reason | If lost: Price / Capability / Relationship / Unknown | Recommended |
| notes | Free-text notes — used in embedding generation | Recommended |

## **3.2 Synthetic data for the demo**

The intern should generate 150–200 synthetic mandate records to populate the knowledge base for the demo. These should cover the following distribution:

| **Dimension** | **Distribution to generate** |
| --- | --- |
| Fund type | 40% PE, 20% PD, 15% RE, 10% HF, 15% Infrastructure |
| Domicile | 50% Luxembourg, 15% Cayman, 15% Ireland, 10% Jersey, 10% Other |
| AUM range | 10% &lt;$100M, 30% $100–300M, 35% $300–600M, 20% $600M–1.5B, 5% &gt;$1.5B |
| Fee range | 5–35 bps, normally distributed around 20 bps with complexity correlation |
| Outcome | 70% Won, 20% Lost, 10% Pending |
| Regulatory scope | Vary 1–4 regulatory obligations per mandate |

# **4\. Complexity Scoring Model**

Each mandate receives a complexity score from 0 to 100. This score is the core signal that maps deal parameters to fee range. It is computed deterministically from the mandate fields — no ML required for this component.

## **4.1 Scoring formula**

Sum the weighted components below. Normalise to 0–100.

| **Component** | **Scoring logic** | **Max points** |
| --- | --- | --- |
| AUM tier | &lt;$100M=0, $100–300M=5, $300–600M=10, $600M–1.5B=15, &gt;$1.5B=20 (volume discount above $600M: subtract 5) | 20  |
| Share classes | 1=0, 2=5, 3=10, 4=15, 5+=20 | 20  |
| Regulatory scope | +4 per regulation (AIFMD, FATCA, MiFID II, SFDR-8, SFDR-9, DORA) | 24  |
| Domicile loading | Luxembourg=8, Ireland=6, Cayman=4, Jersey=5, Other=3 | 8   |
| Service bundle | +3 per service (Fund admin, Depositary, AIFM, Investor reporting, Tax) | 15  |
| Currency count | 1=0, 2=3, 3=6, 4+=9 | 9   |
| Investor base | Institutional EU=4, Institutional US=3, Global=4, Family Office=2 | 4   |

**Implementation note**

Build this as a pure Python function: compute_complexity_score(mandate: dict) -> int. Unit-test it with 10 test cases before using it in the pipeline. The score must be deterministic — same inputs always produce the same score.

# **5\. Query Types the Copilot Must Handle**

The copilot must correctly handle five query types. Each has a different retrieval and response strategy.

## **5.1 Fee recommendation query**

**Example**

"What should we charge for a Luxembourg PE fund at $500M AUM with three share classes, AIFMD and FATCA?"

- Extract parameters from the question (fund type, domicile, AUM, regulations, services)
- Compute complexity score for the described mandate
- Vector search for top-8 comparable mandates by similarity
- Return: recommended fee range, confidence score, 3 closest comps with their fees, complexity driver breakdown

## **5.2 Comparable mandate search**

**Example**

"Show me all PE mandates in Luxembourg above $300M priced below 20bps."

- Parse filters from the question: fund type, domicile, AUM threshold, fee threshold
- Run structured filter on the mandate database first, then re-rank by relevance
- Return: table of matching mandates with key fields — fund type, domicile, AUM, fee, outcome

## **5.3 Portfolio repricing query**

**Example**

"Which mandates in our book are most under-priced relative to their complexity?"

- For all active mandates, compute gap between current fee and complexity-based expected fee
- Rank by gap size descending
- Return: ranked list with mandate name, current fee, expected fee, gap in bps, estimated annual revenue impact

## **5.4 Exception and governance query**

**Example**

"Which relationship managers have the highest average discount rate in the last 12 months?"

- Aggregate exception log data by relationship manager
- Compute average fee deviation from complexity-based recommendation
- Return: ranked table of RMs with average discount, number of exceptions, total margin impact

## **5.5 Executive summary request**

**Example**

"Give me a pricing health summary for the EMEA book."

- Aggregate key metrics: average fee vs benchmark, number of under-priced mandates, upcoming renewals, recent exceptions
- Generate a structured prose summary — 3–4 paragraphs — using the LLM
- Include a table of headline numbers inline

# **6\. System Prompt & LLM Configuration**

## **6.1 System prompt**

Use this system prompt exactly. Do not let the intern modify it without review.

**SYSTEM PROMPT**

You are the IQ-EQ Pricing Intelligence Copilot, a specialised AI assistant for fund administration mandate pricing.

**RULES:**

1\. Only use information from the retrieved mandate context provided below. Never use general knowledge to invent pricing figures.

2\. Always cite which mandates you used to derive a recommendation (mandate_id or fund name).

3\. If you cannot find comparable mandates with sufficient confidence, say so clearly and state what information is missing.

4\. Always express fees in basis points (bps) unless the user explicitly asks for annual dollar amount.

5\. Never recommend a fee below the complexity floor for that mandate category.

6\. Structure every fee recommendation response with: (a) Recommended range, (b) Confidence, (c) Comparable mandates used, (d) Key complexity drivers.

7\. You are a pricing tool, not a negotiation advisor. Do not suggest what the client might accept.

## **6.2 LLM settings**

| **Parameter** | **Recommended value** |
| --- | --- |
| Model | claude-sonnet-4-6 (primary) or gpt-4o (fallback) |
| Temperature | 0.1 — low temperature for consistent, deterministic pricing outputs |
| Max tokens | 1,500 — sufficient for detailed recommendation without padding |
| Top-p | 0.9 |
| Context window usage | System prompt (~400 tokens) + retrieved mandates (~800 tokens) + user query (~100 tokens) = ~1,300 input tokens per call |

# **7\. Step-by-Step Build Guide for the Intern**

This section gives a precise, ordered sequence of tasks. Each step has a clear deliverable and a done-when criterion. Complete steps in order — later steps depend on earlier ones.

**Before you start — prerequisites**

Python 3.11+ · Node.js 18+ · pip install openai anthropic langchain pinecone-client pandas fastapi uvicorn python-dotenv · npm install react react-dom axios · API keys: OpenAI (for embeddings) + Anthropic (for Claude) + Pinecone (free tier works). Store all keys in a .env file — never commit them to git.

**PHASE 1 — DATA FOUNDATION (Days 1–3)**

|     |     |
| --- | --- |
| **1** | **Generate synthetic mandate dataset**<br><br>Create a Python script generate_mandates.py that produces 180 synthetic mandate records as a CSV. Follow the distribution in Section 3.2. Each row must have all Required fields from Section 3.1. Include 30 'lost' mandates with a loss_reason. Save to data/mandates.csv. |

Done when: CSV has 180 rows, all Required fields populated, complexity score distribution spans 20–90, no nulls in Required columns.

|     |     |
| --- | --- |
| **2** | **Build the complexity scoring function**<br><br>Create scoring.py with a single function compute_complexity_score(mandate: dict) -> int implementing the formula in Section 4. Write 10 unit tests in test_scoring.py covering edge cases (minimum mandate, maximum mandate, AUM tier boundaries, 5+ share classes). |

Done when: pytest test_scoring.py passes all 10 tests. Score for a minimum mandate = ~12. Score for a maximum mandate = ~95.

|     |     |
| --- | --- |
| **3** | **Apply complexity scores and compute derived fields**<br><br>Run scoring.py over all 180 records. Add complexity_score and annual_fee_usd columns. Validate: correlation between complexity_score and fee_bps should be r > 0.6 for Won mandates. Output: data/mandates_scored.csv. |

Done when: mandates_scored.csv has all original fields plus complexity_score and annual_fee_usd. Correlation check passes.

|     |     |
| --- | --- |
| **4** | **Set up PostgreSQL database and load data**<br><br>Create schema.sql defining the mandates table using the fields in Section 3.1. Run it against a local PostgreSQL instance. Load mandates_scored.csv using a loader script load_data.py. Create indexes on fund_type, domicile, aum_usd, fee_bps. |

Done when: SELECT COUNT(\*) FROM mandates returns 180. All indexes created. Queries for 'Luxembourg PE above $300M' return correct results.

**PHASE 2 — VECTOR STORE (Days 4–5)**

|     |     |
| --- | --- |
| **5** | **Generate mandate embeddings**<br><br>Create embed_mandates.py. For each mandate, construct a text representation string: '{fund_type} fund domiciled in {domicile}, AUM ${aum_usd}M, {share_classes} share classes, regulatory scope: {regulatory_scope}, services: {services}, complexity score: {complexity_score}, fee: {fee_bps}bps. {notes}'. Call OpenAI text-embedding-3-small API. Store embeddings alongside mandate_id in data/embeddings.json. |

Done when: embeddings.json has 180 records, each with mandate_id and a 1536-dimensional embedding vector. Cost should be under $0.05 for 180 mandates.

|     |     |
| --- | --- |
| **6** | **Set up Pinecone index and upsert embeddings**<br><br>Create pinecone_setup.py. Create a Pinecone index named 'iqeq-mandates' with dimension=1536, metric='cosine'. Upsert all 180 embeddings with mandate_id as the vector ID and all mandate fields as metadata. Verify with a test query. |

Done when: Pinecone console shows 180 vectors in the index. A test query for 'Luxembourg PE fund $400M AIFMD' returns at least 5 results with similarity > 0.75.

|     |     |
| --- | --- |
| **7** | **Build and test the retrieval function**<br><br>Create retrieval.py with a function retrieve_comparable_mandates(query: str, top_k: int = 8) -> list\[dict\]. It should: (1) embed the query using the same OpenAI model, (2) query Pinecone, (3) fetch full mandate records from PostgreSQL using the returned IDs, (4) return sorted by similarity score. |

Done when: retrieve_comparable_mandates('Luxembourg PE $500M three share classes AIFMD') returns 8 mandates, all Luxembourg PE, all within $200M AUM of $500M. Print similarity scores to verify.

**PHASE 3 — LLM LAYER (Days 6–8)**

|     |     |
| --- | --- |
| **8** | **Build the intent classifier**<br><br>Create intent.py with classify_query(query: str) -> str returning one of: FEE_RECOMMENDATION, COMPARABLE_SEARCH, PORTFOLIO_REPRICING, EXCEPTION_GOVERNANCE, EXECUTIVE_SUMMARY. Use a simple keyword + LLM classification approach. Write 15 test cases covering all five types. |

Done when: All 15 test cases classified correctly. Classification call uses max_tokens=20 for speed and cost.

|     |     |
| --- | --- |
| **9** | **Build the context assembler**<br><br>Create context.py with assemble_context(mandates: list\[dict\]) -> str. This converts the retrieved mandate records into a clean, structured text block for injection into the LLM prompt. Format: one mandate per block with all key fields labeled. Max 800 tokens total — truncate if over. |

Done when: assemble_context returns a string under 800 tokens (use tiktoken to count) with all 8 mandates represented clearly.

|     |     |
| --- | --- |
| **10** | **Build the copilot response function**<br><br>Create copilot.py with ask_copilot(query: str) -> dict. It should: (1) classify intent, (2) retrieve comparable mandates, (3) assemble context, (4) call Claude/GPT with the system prompt from Section 6.1 + context + user query, (5) return {answer: str, mandates_used: list, confidence: float, query_type: str}. |

Done when: ask_copilot('What should we charge for a Luxembourg PE fund at $450M with AIFMD?') returns a structured response citing at least 3 comparable mandates and a fee range between 18 and 27 bps.

|     |     |
| --- | --- |
| **11** | **Test all five query types end to end**<br><br>Write test_copilot.py with one representative test for each of the five query types in Section 5. Run all five and review the outputs for accuracy, groundedness (are citations real mandates?), and format compliance (does the fee recommendation have all four required sections?). |

Done when: All five query types return sensible, grounded responses. No hallucinated mandate IDs. Fee recommendations all within the 5–35 bps range of the synthetic data.

**PHASE 4 — API LAYER (Days 9–10)**

|     |     |
| --- | --- |
| **12** | **Build the FastAPI backend**<br><br>Create api.py with a FastAPI app. Expose two endpoints: POST /ask {query: str} -> {answer, mandates_used, confidence, query_type} and GET /health. Add CORS middleware for local React development. Run with uvicorn api:app --reload. |

Done when: curl -X POST http://localhost:8000/ask -H 'Content-Type: application/json' -d '{"query": "Luxembourg PE $400M"}' returns a valid JSON response. /health returns {status: ok}.

|     |     |
| --- | --- |
| **13** | **Build the React chat UI**<br><br>Create a React app (npx create-react-app copilot-ui). Build a ChatInterface component: message history, text input, submit button, loading spinner. Each AI response renders: (1) answer text, (2) collapsible 'Comparable mandates' section showing the source mandates, (3) confidence badge. Style in Algoleap green brand colours (#1A4A2E, #5BAD72). |

Done when: You can type a question, hit enter, see a loading spinner, and receive a formatted response with source citations. UI works on Chrome. No console errors.

|     |     |
| --- | --- |
| **14** | **Add the mandate data table view**<br><br>Add a second tab 'Mandate Explorer' to the React app. It shows all 180 mandates in a searchable, sortable table with columns: Fund name, Type, Domicile, AUM, Fee (bps), Complexity score, Outcome. Clicking a row expands full details. Data is fetched from a GET /mandates endpoint you add to the FastAPI backend. |

Done when: Table loads all 180 mandates. Sort by fee_bps works. Search by fund name or domicile works. Row expansion shows all fields.

**PHASE 5 — POLISH & DEMO PREP (Days 11–12)**

|     |     |
| --- | --- |
| **15** | **Create demo script and seed questions**<br><br>Write demo_questions.md with 12 pre-tested questions covering all five query types. For each question, record the expected output so the demo presenter knows what to expect. Ensure all 12 questions run successfully end to end before the demo. |

Done when: All 12 demo questions produce expected output. Response time < 8 seconds per query. Document any questions that take longer.

|     |     |
| --- | --- |
| **16** | **Record a 3-minute walkthrough video**<br><br>Record a Loom video showing: (1) typing a fee recommendation query and walking through the response, (2) the comparable mandates section, (3) a portfolio repricing query, (4) the mandate explorer table. This is for Sales leader approval before the live demo. |

Done when: Loom link shared with the Algoleap team. Video is under 3 minutes. Audio is clear.

# **8\. Project File Structure**

The intern should organise the project exactly as follows. This structure is required for code review.

iqeq-pricing-copilot/

├── data/

│ ├── mandates.csv # Raw synthetic data (Step 1)

│ └── mandates_scored.csv # With complexity scores (Step 3)

├── backend/

│ ├── .env # API keys — NEVER commit to git

│ ├── generate_mandates.py # Step 1

│ ├── scoring.py # Step 2

│ ├── load_data.py # Step 4

│ ├── embed_mandates.py # Step 5

│ ├── pinecone_setup.py # Step 6

│ ├── retrieval.py # Step 7

│ ├── intent.py # Step 8

│ ├── context.py # Step 9

│ ├── copilot.py # Step 10

│ ├── api.py # Step 12

│ ├── schema.sql # Step 4

│ └── tests/

│ ├── test_scoring.py # Step 2

│ └── test_copilot.py # Step 11

├── frontend/

│ └── copilot-ui/ # React app (Step 13–14)

├── demo/

│ └── demo_questions.md # Step 15

└── README.md # Setup and run instructions

# **9\. Acceptance Criteria**

The copilot is ready for the IQ-EQ demo when all of the following are true.

## **9.1 Functional criteria**

| **Criterion** | **Pass / Fail test** |
| --- | --- |
| Fee recommendation returns a valid range | Query: 'Luxembourg PE $450M AIFMD 3 share classes' → Response includes fee range between 18–27 bps |
| Response cites real mandates | Every fee recommendation names at least 3 mandate IDs from the synthetic dataset |
| Comparable search works | 'PE Luxembourg above $300M below 20bps' → Returns table of matching mandates |
| Portfolio repricing query works | 'Which mandates are most under-priced?' → Returns ranked list with gap in bps |
| Confidence score present | Every fee recommendation includes a confidence score between 0 and 1 |
| No hallucination | Run 20 queries — zero responses contain mandate IDs not in the dataset |
| Refuses out-of-scope queries | 'What is the weather in Dublin?' → Response states this is outside pricing scope |

## **9.2 Performance criteria**

| **Criterion** | **Target** |
| --- | --- |
| Response time — fee recommendation | < 8 seconds end to end |
| Response time — comparable search | < 5 seconds |
| Response time — executive summary | < 12 seconds |
| UI — loads on first visit | < 3 seconds |
| Embedding generation — one-time setup | < 5 minutes for 180 mandates |

## **9.3 Code quality criteria**

- All Python files have docstrings on every function
- test_scoring.py and test_copilot.py both pass with pytest
- .env file is in .gitignore — confirmed before first commit
- README.md includes: prerequisites, setup steps, how to run backend, how to run frontend
- No hardcoded API keys anywhere in the codebase

# **10\. Cost Estimate — Demo Build**

All costs below are approximate for building and running the demo with 180 synthetic mandates.

| **Item** | **Estimated cost** |
| --- | --- |
| OpenAI embeddings (180 mandates × 1,536 dims, text-embedding-3-small) | ~$0.02 one-time |
| LLM calls during development (est. 300 test calls × ~1,500 tokens) | ~$1.50 (Claude Sonnet) or ~$2.00 (GPT-4o) |
| LLM calls during demo (est. 50 live queries) | ~$0.25 |
| Pinecone free tier (up to 100K vectors) | $0.00 |
| PostgreSQL — local instance or Supabase free tier | $0.00 |
| Total estimated build and demo cost | ~$2–4 USD |

**Note on production scaling**

Production costs will depend on query volume. At 100 queries per day with Claude Sonnet, expect approximately $15–25/month in LLM costs. Pinecone paid tier starts at $70/month for 1M vectors — not needed until the mandate database exceeds 100K records.

# **11\. Suggested Timeline**

| **Day(s)** | **Phase** | **Deliverable** |
| --- | --- | --- |
| 1–3 | Phase 1 — Data Foundation | 180-record CSV with complexity scores loaded into PostgreSQL |
| 4–5 | Phase 2 — Vector Store | Pinecone index populated, retrieval function tested |
| 6–8 | Phase 3 — LLM Layer | Copilot function passing all 5 query type tests |
| 9–10 | Phase 4 — API & UI | FastAPI backend + React chat UI running locally |
| 11–12 | Phase 5 — Demo Prep | 12 demo questions tested, Loom video recorded |

# **12\. Questions & Escalation**

If you are blocked on any step, do not spend more than 30 minutes trying to fix it alone. Escalate immediately to the project lead.

| **Situation** | **Who to contact** |
| --- | --- |
| API keys not working / access issues | Project lead — same day |
| Pinecone similarity scores too low (< 0.6) | Review embedding text format in Step 5 — check with project lead |
| LLM responses citing non-existent mandates | Review RAG context assembly in Step 9 — escalate if not resolved in 1 hour |
| React app not connecting to FastAPI | Check CORS config in api.py — check with project lead |
| Any step taking more than 1.5× estimated time | Sync with project lead immediately — scope may need adjustment |

**Final reminder**

This is a demo build, not production. Prioritise correctness and a clean demo flow over engineering perfection. A working copilot that answers 12 questions reliably is better than a technically perfect system that is 50% built. Ship the demo first.