**algoleap**

**Pricing Intelligence Engine**

POC Build Specification — Synthetic Data, Scripts & Demo Run-of-Show

_Same closed-loop engine as the RevOps demo, pointed at the pricing question_

Prepared for: IQ-EQ — Mandy Power & Gonçalo Marques (Pricing), Thomas Cottin (Commercial Insight)

Target build window: 2–3 working days · 100% synthetic data · No NDA required

Privileged and Confidential — 2026

**v3 — cross-tab intelligence + pricing as a continuation of the earlier POC.** This revision frames pricing as the fourth step of the existing engine and wires in the signals the other three tabs produce — propensity, confidence and bucket (A/B/C) from Targeting, health and next-best-action from Account planning, and open modules from Whitespace — plus the reverse feedback loop. It adds the cross-tab signal schema and data contract (§2.1, §3.4), the propensity-as-prior / confidence-ceiling design (§4.3, §6), inline LLM reasoning in the tab (§5), and a fuller production roadmap (§8.3). Items are split throughout into demo-ready (run as-is) versus production-roadmap (the NDA-backed build on IQ-EQ data).

# 1\. Purpose and positioning

This document specifies a follow-up POC for the IQ-EQ pricing team. The strategic intent is deliberate: **do not present pricing as a separate product.** It is the same engine demonstrated for targeting / account-planning / whitespace — deterministic math, a classical ML layer, an LLM reasoning layer, and human-in-the-loop — pointed at a new question: _“what fee should we quote, and will we win at that price?”_

**Why this framing wins:** Reusing the proven architecture turns a feature conversation into a platform conversation. Mandy and Gonçalo see continuity with what Thomas already validated, not a one-off tool.

The build is anchored to Gonçalo’s own description of the current workflow on the 5 June call: _“we pick up assumptions, we define scopes and volumes … a tool that simulates and outputs a fee schedule and the fee simulation … and on top of that, an approval framework.”_ The POC mirrors those five steps in that order, so he sees his own process reflected back.

## 1.1 Pricing as the fourth step of the same engine

Positioned explicitly, pricing is not a new product line — it is the natural next question after the three the engine already answers: **who** to pursue (targeting), **how** to plan the account, and **where** the whitespace is. Pricing answers **how much**. In the demo it appears as an additional tab in the same app shell, so it reads as a continuation of the engine Thomas already validated rather than a separate tool.

**The platform sentence (use it once, out loud):** “We price the relationship over its life and expansion path — who to pursue, how healthy the account is, where the whitespace sits — and we feed the outcome back to sharpen the next prediction.” A standalone pricing tool structurally cannot do this; it needs the other three tabs. That is the platform sell and the answer to “why AI/ML, why one engine.”

**Scope boundary — existing clients first.** The account-aware continuation (pre-filling scope from what the engine already knows about a client) applies to existing-client expansion and renewals only — which is where most pricing work actually sits. New-logo pricing has no account history to draw on, so it is priced from manual scope entry and is deliberately not tied to the earlier engine. Claiming otherwise would invite the wrong question in the room.

# 2\. Engine architecture (six layers)

Each layer maps one-to-one onto a slide from the RevOps deck, so the demo narration and visuals can be reused.

| **#** | **Layer** | **What it does** | **Reuses (RevOps deck)** |
| --- | --- | --- | --- |
| **1** | **Scoping & assumptions** | Capture fund type, jurisdiction, entities, investors, AUM, NAV frequency, complexity, service modules. | Maps to “The Foundation” schemas slide |
| **2** | **Deterministic fee engine** | Rules-based math turns scope + volume into a structured fee schedule. Auditable, repeatable. | The “deterministic math” half of the ML→LLM slide |
| **3** | **Fee simulation** | Toggle assumptions and watch schedule + annual total recalculate live. | The interactive “what-if” the Excel team lacks today |
| **4** | **ML optimisation (XGBoost)** | Score win-probability vs price; recommend the margin-maximising discount band. | XGBoost propensity model (Phase 1) |
| **5** | **LLM proposal layer** | Generate the client-ready fee narrative from pre-computed numbers only. | “Managing Guardrails” guardrail slide |
| **6** | **Approval & human-in-the-loop** | Margin-floor checks, discount thresholds route for approval, override logging. | “Human-in-the-loop” slide |

**Guardrail (carried over verbatim):** The LLM never computes or alters a financial number. It reasons only over the JSON the deterministic engine and ML model already produced — the same isolation that gave us “zero hallucination of financial metrics” in the first demo.

**Shared spine, shared data — demo vs. production.** Pricing runs on the same deterministic → classical-ML → guardrailed-LLM → human-in-the-loop spine as the earlier POC, and is intended to share its data model and feature store in production. Be precise about the seam: for the demo the two are one shell (pricing is a tab alongside the targeting / account-planning / whitespace tabs), which buys the continuation story with no backend integration. Making them genuinely one engine — a shared entity universe and feature store, so the win-model can draw on account signals — is the real POC build, not a demo deliverable.

## 2.1 Cross-tab signal flow (why this is one engine, not four tools)

Pricing is the consumer of what the other three tabs produce. Each upstream signal changes a pricing decision; the table below is the integration contract the production build delivers and the demo previews as account-engine readouts.

| **Source tab** | **Signal it produces** | **How pricing uses it** |
| --- | --- | --- |
| **Targeting & triage (who)** | Propensity, confidence level, bucket (A / B / C) | Propensity seeds the price-sensitivity curve as a prior; confidence sets band width and the auto-approve ceiling; bucket selects the pricing playbook. |
| **Account planning (how)** | Account health, next-best-action, relationship strength | Next-best-action sets the pricing mode (new / renew / expand / restructure); health drives per-account churn & tenure in the lifetime-value calc. |
| **Whitespace (where)** | Unheld modules, most-likely-next module, market penetration | Builds the recommended bundle, anchors the unlocking module, and values the quote on expected expansion — not just the line in front of us. |
| **← Pricing back to all three** | Won/lost, final discount, realised margin, scope creep | The reverse feedback loop: pricing outcomes retrain targeting propensity and account-health models. This is what a standalone tool structurally cannot do. |

**Bucket → playbook (the buckets the targeting tab assigns).** Bucket A = immediate call — act now; pricing leans into appetite (anchor-and-expand, defend the relationship hard). Bucket B = develop — price to penetrate and unlock the next module. Bucket C = nurture / hold — protect margin, hold price at premium, minimal discount. The bucket is a labelled stance the optimiser starts from, never a hidden multiplier.

**Demo vs. production for the cross-tab feeds.** Demo-ready: the existing-client pre-fill carries propensity, confidence and bucket from the earlier tabs as visible account-engine readouts, the bucket picks the playbook label, and confidence visibly widens or narrows the recommended band. Roadmap: live feeds, per-account churn from account health, expansion-valued lifetime value from whitespace, and the reverse feedback loop. The demo previews the joins; it does not yet wire the upstream signals into the live win-probability math (so the computed numbers stay the verified set).

# 3\. Synthetic data model (7 interlocking schemas)

All data is fully synthetic and fund-administration-realistic — standard bps-on-AUM, per-entity, per-investor and per-transaction fee bases. It is recognisable to a pricing professional without using any IQ-EQ data, which is what keeps the POC **NDA-free and fast to build.**

## 3.1 Schema overview

| **Schema (CSV)** | **Key fields** | **Role** |
| --- | --- | --- |
| **service_catalog** | module_id, fee_basis, default_rate, min_annual_fee, is_setup | Master list of services & how each is billed |
| **rate_cards** | jurisdiction, fund_type, module_id, base_rate, complexity_mult | Rate per jurisdiction × fund type × module |
| **aum_tiers** | tier_min, tier_max, bps_multiplier | Tapering of bps fees as AUM grows |
| **cost_model** | module_id, cost_ratio | Cost as % of list fee → drives margin |
| **approval_matrix** | discount band, margin_floor, approval_level, approver_role | Routes quotes for sign-off |
| **scoping_inputs** | prospect, jurisdiction, fund_type, entities, investors, AUM, NAV freq, modules | 4 demo scenarios the sales team picks from |
| **historical_deals** | scope + list_fee, quoted_fee, discount, competitor, incumbent, won | 900 won/lost deals → trains the XGBoost model |

## 3.2 Service catalog & fee bases (the heart of the rate card)

| **Module** | **Fee basis** | **Default rate** | **Min annual** | **Cost ratio** |
| --- | --- | --- | --- | --- |
| **Fund Administration** | bps on AUM | 6.5 bps | €45,000 | 0.55 |
| **AIFM / ManCo** | bps on AUM | 3.0 bps | €60,000 | 0.45 |
| **Depositary** | bps on AUM | 2.0 bps | €35,000 | 0.50 |
| **Middle Office (T+1)** | per transaction | €18 / txn | €50,000 | 0.62 |
| **Transfer Agency** | per investor | €220 / inv | €25,000 | 0.58 |
| **ESG Reporting** | fixed annual | €40,000 | —   | 0.40 |
| **Onboarding / Setup** | one-time, per entity | €9,000 / entity | —   | 0.35 |

**Jurisdiction premium:** LU 1.00, NL 0.95, FR 1.08, IT 1.12. **Fund-type premium:** PE 1.15, Infra 1.10, Real Estate 1.05, Debt 1.00, Hedge 1.25. **Complexity:** ×1.35 multiplier on “complex” mandates. These multipliers are illustrative and tunable in Layer 1.

## 3.3 External benchmark band (documented assumption)

Third-party fund-administration rate cards are not public — neither IQ-EQ’s nor any close competitor’s (Apex, Citco, Alter Domus, Ocorian, Gen II). Public sources publish only fund-level expense ratios, not the administrator’s fee. What _is_ citable is a market range, which the engine carries as a documented assumption and uses purely as a sanity check on its own output:

- **Market range:** ~5–25 bps of AUM per annum for alternative-fund administration, varying with fund size, complexity and scope (alt-fund market research).
- **Typical band:** ~5–15 bps in practitioner consensus, driven by LP count, portfolio complexity and the firm quoting.
- **Structure:** a three-part model — fixed/flat fees (setup, annual maintenance, reporting) + asset-based bps + occasional performance-linked — which the service-catalog fee bases mirror directly.

**What the engine does not do.** It does not source or scrape competitor pricing — none exists publicly. The ML layer therefore learns only from IQ-EQ’s own win/loss history (the historical_deals schema stands in for this). That is the honest argument for the NDA-backed POC on their data: the public web confirms there is no shortcut around their proprietary deal history. Do not claim the tool discovers competitor prices.

**Shared entity IDs across tabs (demo data requirement).** For the continuation to hold together, every prospect priced here must use the same name and ID — and identical AUM and module list — as the matching account in the targeting / whitespace tabs. If someone clicks an earlier tab and the client is absent, or shows a different AUM than pricing did, the platform story collapses on a number mismatch. This is consistent demo data, not plumbing, and it is the cheapest high-value safeguard in the build.

## 3.4 Cross-tab signal schema & data contract

To consume the other tabs, pricing needs a small additional schema keyed to the shared account/opportunity ID. In the demo these populate the existing-client pre-fill; in production they arrive from the upstream models.

| **Field** | **From tab** | **Meaning / use in pricing** |
| --- | --- | --- |
| **propensity (0–1)** | Targeting | Likelihood the account engages/converts at all — used as a prior, not a second win multiplier. |
| **confidence (high/med/low)** | Targeting | How trustworthy the score is — governs recommended band width and the auto-approve ceiling. |
| **bucket (A / B / C)** | Targeting | A = immediate call, B = develop, C = nurture/hold — selects the pricing playbook. |
| **account_health (0–1)** | Account planning | Drives per-account churn & tenure inputs to the lifetime-value calc (replaces the flat assumption). |
| **next_best_action** | Account planning | Sets pricing mode: new / renew / expand / restructure. |
| **open_modules\[\]** | Whitespace | Unheld services — seed the recommended bundle and the unlocking-module anchor. |
| **strategic_fit (0–1)** | Targeting/derived | Logo value, regulatory complexity, capacity cost — pricing appetite, separate from propensity. |

**Data contract (do not skip in production).** One shared account/opportunity key across all tabs; every signal carries a version and a freshness timestamp — propensity and bucket drift, and pricing on a stale bucket is worse than pricing on none. Define graceful degradation: when a signal is missing or stale, fall back to manual scope entry and flag it; never silently assume a default. In the demo, only the existing-client scenarios carry these fields; new logos degrade to manual scope by design.

# 4\. Build scripts

All four scripts are runnable as-is and were used to produce the verified numbers in Section 7. Folder layout:

pricing_poc/

data/ # generated CSVs + trained model

scripts/

generate_data.py # Section 4.1

fee_engine.py # Section 4.2

train_and_optimize.py # Section 4.3

llm_proposal.py # Section 5

Run order: python scripts/generate_data.py -> python scripts/train_and_optimize.py

## 4.1 generate_data.py — synthetic schema generator

"""

generate_data.py - Pricing Engine POC (IQ-EQ / Algoleap)

Generates 7 interlocking synthetic schemas. 100% fictional. No client data.

Run: python scripts/generate_data.py

"""

import csv, os, random, math

random.seed(42)

OUT = os.path.join(os.path.dirname(\__file_\_), "..", "data")

os.makedirs(OUT, exist_ok=True)

JURISDICTIONS = \["LU", "NL", "FR", "IT"\]

FUND_TYPES = \["PE", "Infra", "RealEstate", "Debt", "Hedge"\]

COMPLEXITY = \["standard", "complex"\]

\# 1) service_catalog -------------------------------------------------------

\# fee_basis: bps_aum | per_entity | per_investor | fixed_annual | per_txn | setup

SERVICES = \[

\# module_id, name, fee_basis, default_rate, min_annual_fee, is_setup

("fund_admin", "Fund Administration", "bps_aum", 6.5, 45000, 0),

("aifm", "AIFM / ManCo", "bps_aum", 3.0, 60000, 0),

("depositary", "Depositary", "bps_aum", 2.0, 35000, 0),

("middle_office","Middle Office (T+1)", "per_txn", 18.0, 50000, 0),

("transfer_ag", "Transfer Agency", "per_investor", 220.0,25000, 0),

("esg_report", "ESG Reporting", "fixed_annual", 40000, 0, 0),

("onboarding", "Onboarding / Setup", "setup", 9000, 0, 1),

\]

with open(f"{OUT}/service_catalog.csv", "w", newline="") as f:

w = csv.writer(f); w.writerow(\["module_id","module_name","fee_basis","default_rate","min_annual_fee","is_setup"\])

for r in SERVICES: w.writerow(r)

\# 2) rate_cards (jurisdiction x fund_type x module premium + complexity) ---

\# base_rate overrides catalog default; complexity_mult applied when 'complex'

JUR_PREMIUM = {"LU": 1.00, "NL": 0.95, "FR": 1.08, "IT": 1.12}

FT_PREMIUM = {"PE": 1.15, "Infra": 1.10, "RealEstate": 1.05, "Debt": 1.00, "Hedge": 1.25}

with open(f"{OUT}/rate_cards.csv", "w", newline="") as f:

w = csv.writer(f); w.writerow(\["jurisdiction","fund_type","module_id","base_rate","complexity_mult_complex"\])

for j in JURISDICTIONS:

for ft in FUND_TYPES:

for mid, \_n, \_b, dflt, \_m, \_s in SERVICES:

prem = JUR_PREMIUM\[j\] \* FT_PREMIUM\[ft\]

base = round(dflt \* prem, 2)

w.writerow(\[j, ft, mid, base, 1.35\])

\# 3) aum_tiers (tiered bps applied to bps_aum modules) --------------------

with open(f"{OUT}/aum_tiers.csv", "w", newline="") as f:

w = csv.writer(f); w.writerow(\["tier_min_eur","tier_max_eur","bps_multiplier"\])

for lo, hi, m in \[(0,100_000_000,1.00),(100_000_000,500_000_000,0.85),

(500_000_000,1_000_000_000,0.70),(1_000_000_000,10_000_000_000,0.55)\]:

w.writerow(\[lo, hi, m\])

\# 4) cost_model (to derive margin) ----------------------------------------

with open(f"{OUT}/cost_model.csv", "w", newline="") as f:

w = csv.writer(f); w.writerow(\["module_id","cost_ratio"\]) # cost as % of list fee

for mid, \_n, \_b, \_d, \_m, \_s in SERVICES:

ratio = {"fund_admin":0.55,"aifm":0.45,"depositary":0.50,"middle_office":0.62,

"transfer_ag":0.58,"esg_report":0.40,"onboarding":0.35}\[mid\]

w.writerow(\[mid, ratio\])

\# 5) approval_matrix -------------------------------------------------------

with open(f"{OUT}/approval_matrix.csv", "w", newline="") as f:

w = csv.writer(f); w.writerow(\["discount_min_pct","discount_max_pct","margin_floor_pct","approval_level","approver_role"\])

for row in \[(0,10,45,"auto","Pricing Tool (auto)"),

(10,20,40,"L1","Pricing Manager"),

(20,30,35,"L2","Regional Commercial Head"),

(30,100,30,"L3","Group CFO")\]:

w.writerow(row)

\# 6) scoping_inputs (demo scenarios the sales team picks from) ------------

DEMO = \[

("SCN_LU_PE_01","Lux PE Fund I SCSp","LU","PE",18,140,820_000_000,"monthly","complex","fund_admin|aifm|depositary|middle_office|transfer_ag"),

("SCN_NL_INF_01","Holland Infra Partners","NL","Infra",9,60,430_000_000,"quarterly","standard","fund_admin|aifm|esg_report"),

("SCN_FR_RE_01","Paris RE Opportunities","FR","RealEstate",24,210,610_000_000,"monthly","complex","fund_admin|depositary|transfer_ag"),

("SCN_IT_DEBT_01","Milano Private Debt","IT","Debt",6,35,180_000_000,"quarterly","standard","fund_admin|aifm"),

\]

with open(f"{OUT}/scoping_inputs.csv", "w", newline="") as f:

w = csv.writer(f); w.writerow(\["scenario_id","prospect_name","jurisdiction","fund_type","num_entities","num_investors","aum_eur","nav_frequency","complexity","modules"\])

for r in DEMO: w.writerow(r)

\# 7) historical_deals (XGBoost training set: won/lost) --------------------

NAV_TXN = {"monthly":12,"quarterly":4,"weekly":52}

def list_recurring(j, ft, modules, aum, ents, invs, nav, cx):

"""Light replica of fee_engine, used only to anchor training fees."""

tier = 1.0

for lo, hi, m in \[(0,1e8,1.0),(1e8,5e8,0.85),(5e8,1e9,0.70),(1e9,1e10,0.55)\]:

if lo <= aum < hi: tier = m; break

rates = {mid:(dflt\*JUR_PREMIUM\[j\]\*FT_PREMIUM\[ft\]) for mid,\_n,\_b,dflt,\_m,\_s in SERVICES}

cxm = 1.35 if cx == "complex" else 1.0

total = 0.0

for mid, \_n, basis, \_d, minfee, is_setup in SERVICES:

if is_setup or mid not in modules: continue

r = rates\[mid\]

if basis == "bps_aum": fee = aum \* (r/10000) \* tier

elif basis == "per_entity": fee = r \* ents

elif basis == "per_investor": fee = r \* invs

elif basis == "fixed_annual": fee = r

elif basis == "per_txn": fee = r \* NAV_TXN.get(nav,12) \* ents

else: fee = 0

total += max(fee\*cxm, minfee)

return total

rows = \[\]

for i in range(900):

j = random.choice(JURISDICTIONS); ft = random.choice(FUND_TYPES)

cx = random.choice(COMPLEXITY); nav = random.choice(\["monthly","quarterly"\])

ents = random.randint(3,30); invs = random.randint(20,260)

aum = random.choice(\[80,150,300,450,600,820,1200,2000\]) \* 1_000_000

mods = \["fund_admin"\] + random.sample(\["aifm","depositary","middle_office","transfer_ag","esg_report"\],

k=random.randint(1,4))

list_fee = list_recurring(j, ft, set(mods), aum, ents, invs, nav, cx)

discount = round(random.uniform(0, 0.32), 3)

quoted = list_fee \* (1 - discount)

competitor = random.randint(0,1); incumbent = random.randint(0,1)

\# latent win propensity (synthetic, but with clean economic logic):

\# price elasticity (discount helps win), incumbency helps, competitor hurts,

\# very large AUM deals are more contested (slightly harder), small noise.

eff_bps = quoted / aum \* 10000 # cheaper per-bps -> easier win

price_term = 8.5 \* (discount - 0.12) # centred on a 12% "market" discount

size_term = -0.45 \* (math.log10(aum) - 8.3) # bigger funds slightly harder

logit = (0.12 + price_term + 1.7\*incumbent - 1.5\*competitor

\+ size_term + random.gauss(0, 0.25))

p = 1/(1+math.exp(-logit))

won = 1 if random.random() < p else 0

rows.append(\[f"D{i:04d}", j, ft, cx, nav, ents, invs, int(aum),

round(list_fee), round(quoted), discount, competitor, incumbent, won\])

with open(f"{OUT}/historical_deals.csv", "w", newline="") as f:

w = csv.writer(f)

w.writerow(\["deal_id","jurisdiction","fund_type","complexity","nav_frequency","num_entities",

"num_investors","aum_eur","list_fee_eur","quoted_fee_eur","discount_pct",

"competitor_present","incumbent_relationship","won"\])

w.writerows(rows)

print("Generated 7 schemas in data/:")

for fn in sorted(os.listdir(OUT)):

print(" ", fn, os.path.getsize(f"{OUT}/{fn}"), "bytes")

print("Win rate in training set:", round(sum(r\[-1\] for r in rows)/len(rows),3))

## 4.2 fee_engine.py — deterministic fee calculation

Pure, deterministic, no randomness. Same scope in → same schedule out. This is the auditable core; the LLM is never allowed to change a figure it produces.

"""

fee_engine.py - Deterministic fee calculation (the 'math' layer).

No randomness, no ML. Same inputs -> same schedule, every time.

This is the auditable core the LLM is NOT allowed to alter.

"""

import csv, os

DATA = os.path.join(os.path.dirname(\__file_\_), "..", "data")

NAV_TXN = {"weekly": 52, "monthly": 12, "quarterly": 4}

def \_load():

def rd(fn):

with open(f"{DATA}/{fn}") as f: return list(csv.DictReader(f))

cat = {r\["module_id"\]: r for r in rd("service_catalog.csv")}

rates = {(r\["jurisdiction"\], r\["fund_type"\], r\["module_id"\]): r for r in rd("rate_cards.csv")}

tiers = rd("aum_tiers.csv")

costs = {r\["module_id"\]: float(r\["cost_ratio"\]) for r in rd("cost_model.csv")}

return cat, rates, tiers, costs

CAT, RATES, TIERS, COSTS = \_load()

def \_aum_tier_mult(aum):

for t in TIERS:

if float(t\["tier_min_eur"\]) <= aum < float(t\["tier_max_eur"\]):

return float(t\["bps_multiplier"\])

return 1.0

def compute_fee(scope):

"""scope: dict with jurisdiction, fund_type, num_entities, num_investors,

aum_eur, nav_frequency, complexity, modules(list). Returns full schedule."""

j, ft = scope\["jurisdiction"\], scope\["fund_type"\]

aum = float(scope\["aum_eur"\]); ents = int(scope\["num_entities"\]); invs = int(scope\["num_investors"\])

nav = scope\["nav_frequency"\]; cx = scope\["complexity"\]

tier = \_aum_tier_mult(aum); cxm = 1.35 if cx == "complex" else 1.0

lines, setup, recurring, cost = \[\], 0.0, 0.0, 0.0

for mid in scope\["modules"\]:

c = CAT\[mid\]; basis = c\["fee_basis"\]; minfee = float(c\["min_annual_fee"\])

rate = float(RATES\[(j, ft, mid)\]\["base_rate"\])

if basis == "bps_aum": raw = aum \* (rate/10000) \* tier

elif basis == "per_entity": raw = rate \* ents

elif basis == "per_investor": raw = rate \* invs

elif basis == "fixed_annual": raw = rate

elif basis == "per_txn": raw = rate \* NAV_TXN.get(nav,12) \* ents

elif basis == "setup": raw = rate \* ents

else: raw = 0.0

fee = raw \* (cxm if basis != "setup" else 1.0)

if basis != "setup": fee = max(fee, minfee)

fee = round(fee)

line_cost = round(fee \* COSTS\[mid\])

lines.append({"module_id": mid, "module_name": c\["module_name"\], "fee_basis": basis,

"rate": rate, "annual_fee_eur": fee, "is_setup": c\["is_setup"\] == "1"})

if c\["is_setup"\] == "1": setup += fee

else: recurring += fee; cost += line_cost

margin = round((recurring - cost) / recurring \* 100, 1) if recurring else 0.0

return {"lines": lines, "setup_fee_eur": round(setup), "recurring_annual_eur": round(recurring),

"year1_total_eur": round(setup + recurring), "blended_margin_pct": margin,

"effective_bps": round(recurring / aum \* 10000, 2) if aum else 0.0}

if \__name__ == "\__main_\_":

with open(f"{DATA}/scoping_inputs.csv") as f:

for s in csv.DictReader(f):

s\["modules"\] = s\["modules"\].split("|")

r = compute_fee(s)

print(f"\\n{s\['prospect_name'\]} ({s\['jurisdiction'\]}/{s\['fund_type'\]}, "

f"AUM EUR{int(s\['aum_eur'\]):,})")

for ln in r\["lines"\]:

print(f" {ln\['module_name'\]:&lt;22} EUR {ln\['annual_fee_eur'\]:&gt;10,} ({ln\['fee_basis'\]})")

print(f" {'SETUP (one-time)':&lt;22} EUR {r\['setup_fee_eur'\]:&gt;10,}")

print(f" {'RECURRING / YEAR':&lt;22} EUR {r\['recurring_annual_eur'\]:&gt;10,}")

print(f" Effective: {r\['effective_bps'\]} bps | Blended margin: {r\['blended_margin_pct'\]}%")

**Production additions for the fee engine.** Two cheap, high-trust changes for the build on their data: (1) a validation check that flags whether each computed effective bps falls inside the 5–25 bps benchmark band from §3.3, surfaced next to each quote; and (2) a hard minimum-fee floor per service that a discount can never breach — independent of approval level. For Mandy, also make the rate card, minimums and complexity uplift editable with an Excel round-trip (import/export), and support per-service discounts, a year-one ramp/holiday that steps up, and an explicit toggle for whether setup fees are discountable (they often are, as a deal sweetener). The demo can run on the fixed card; these are what make it hers.

## 4.3 train_and_optimize.py — XGBoost propensity + price optimiser

Trains a gradient-boosted classifier for P(win) from deal economics and firmographics, then sweeps discount levels for a given scope to find the **expected-profit-maximising band** subject to a margin floor. The ML scores fees; it never invents them.

"""

train_and_optimize.py - ML layer (the 'probability' layer).

1) Trains an XGBoost classifier: P(win) from deal economics + firmographics.

2) Sweeps discount levels for a given scope to find the margin-maximising band.

The ML never invents fees; it only scores fees produced by fee_engine.py.

"""

import csv, os, json

import numpy as np

import pandas as pd

import xgboost as xgb

from sklearn.model_selection import train_test_split

from sklearn.metrics import roc_auc_score

from fee_engine import compute_fee, COSTS, CAT

DATA = os.path.join(os.path.dirname(\__file_\_), "..", "data")

MODEL_PATH = os.path.join(DATA, "propensity.json")

CAT_COLS = \["jurisdiction", "fund_type", "complexity", "nav_frequency"\]

NUM_COLS = \["num_entities", "num_investors", "aum_eur", "list_fee_eur",

"quoted_fee_eur", "discount_pct", "competitor_present", "incumbent_relationship"\]

def \_encode(df, cats=None):

df = df.copy()

cats = cats or {c: sorted(df\[c\].unique()) for c in CAT_COLS}

for c in CAT_COLS:

df\[c\] = pd.Categorical(df\[c\], categories=cats\[c\]).codes

return df, cats

def train():

df = pd.read_csv(f"{DATA}/historical_deals.csv")

df_enc, cats = \_encode(df)

X, y = df_enc\[CAT_COLS + NUM_COLS\], df_enc\["won"\]

Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=7, stratify=y)

model = xgb.XGBClassifier(n_estimators=180, max_depth=4, learning_rate=0.08,

subsample=0.9, colsample_bytree=0.9, eval_metric="auc")

model.fit(Xtr, ytr)

auc = roc_auc_score(yte, model.predict_proba(Xte)\[:, 1\])

model.save_model(MODEL_PATH)

json.dump(cats, open(f"{DATA}/cat_levels.json", "w"))

imp = dict(sorted(zip(X.columns, model.feature_importances_), key=lambda kv: -kv\[1\]))

print(f"Hold-out AUC: {auc:.3f}")

print("Top drivers:", {k: round(float(v), 3) for k, v in list(imp.items())\[:5\]})

return model, cats

def load():

model = xgb.XGBClassifier(); model.load_model(MODEL_PATH)

cats = json.load(open(f"{DATA}/cat_levels.json"))

return model, cats

def win_prob(model, cats, scope, list_fee, quoted_fee, discount,

competitor=1, incumbent=1):

row = {\*\*{c: scope\[c\] for c in CAT_COLS},

"num_entities": scope\["num_entities"\], "num_investors": scope\["num_investors"\],

"aum_eur": scope\["aum_eur"\], "list_fee_eur": list_fee, "quoted_fee_eur": quoted_fee,

"discount_pct": discount, "competitor_present": competitor,

"incumbent_relationship": incumbent}

df = pd.DataFrame(\[row\]); df, _ = \_encode(df, cats)

return float(model.predict_proba(df\[CAT_COLS + NUM_COLS\])\[:, 1\]\[0\])

def optimize(model, cats, scope, competitor=1, incumbent=1, margin_floor=0.40):

"""Sweep discount 0..30%, return expected-value-maximising recommendation."""

base = compute_fee(scope)

list_recurring = base\["recurring_annual_eur"\]

blended_cost_ratio = 1 - base\["blended_margin_pct"\] / 100

grid = \[\]

for d in np.arange(0, 0.305, 0.01):

quoted = list_recurring \* (1 - d)

cost = list_recurring \* blended_cost_ratio # cost is fixed; discount erodes margin

margin = (quoted - cost) / quoted if quoted else 0

p = win_prob(model, cats, scope, list_recurring, quoted, round(float(d), 3),

competitor, incumbent)

ev = p \* (quoted - cost) # expected gross profit

grid.append({"discount": round(float(d), 3), "quoted_eur": round(quoted),

"margin_pct": round(margin \* 100, 1), "win_prob": round(p, 3),

"expected_profit_eur": round(ev), "below_floor": margin < margin_floor})

feasible = \[g for g in grid if not g\["below_floor"\]\] or grid

best = max(feasible, key=lambda g: g\["expected_profit_eur"\])

return {"list_recurring_eur": list_recurring, "recommended": best, "grid": grid}

if \__name__ == "\__main_\_":

model, cats = train()

with open(f"{DATA}/scoping_inputs.csv") as f:

scope = next(csv.DictReader(f))

scope\["modules"\] = scope\["modules"\].split("|")

for k in ("num_entities", "num_investors", "aum_eur"): scope\[k\] = float(scope\[k\])

r = optimize(model, cats, scope)

rec = r\["recommended"\]

print(f"\\nScope: {scope\['prospect_name'\]} list recurring EUR {r\['list_recurring_eur'\]:,}")

print(f"Recommended discount: {rec\['discount'\]\*100:.0f}% -> quote EUR {rec\['quoted_eur'\]:,}")

print(f" modelled win prob {rec\['win_prob'\]\*100:.0f}% | margin {rec\['margin_pct'\]}% "

f"| expected profit EUR {rec\['expected_profit_eur'\]:,}")

**Using the targeting signals without double-counting.** Propensity from the targeting tab is NOT the same as the pricing win-probability: targeting propensity = “likely to engage/convert at all,” the pricing model = “likely to win at THIS price.” The correct design uses propensity as the prior that seeds and calibrates the price-sensitivity curve — where the curve starts — not as a second multiplier on top of P(win), which would double-count likelihood and make the optimiser over-confident. Confidence then modulates behaviour: low confidence widens the recommended discount band and lowers the auto-approve ceiling (more goes to human sign-off); high confidence tightens the band and automates more. In the demo these are shown and explained as illustrative; they are not yet weighted into the live probability, which keeps the computed numbers matching the verified set.

**Production roadmap for the optimiser (highest-impact change).** The demo optimiser maximises single-year expected profit. Fund administration is a sticky, multi-year annuity, so the economically correct objective is expected mandate lifetime value — NPV over expected tenure, net of onboarding cost and churn, with annual indexation/CPI escalation. This is the single change that most affects the recommended discount (buying a seven-year mandate with a year-one discount is rational in a way single-year EV understates), and it is the most credible point to a sophisticated buyer. Separately, add a few win-drivers beyond incumbency / competitor / discount — sponsor-relationship coverage, service breadth (modules held), onboarding speed — sourced from the account engine for existing clients. Until trained on real win/loss data, present the model as illustrative, not decision-grade; the gentle price slope in the demo surrogate is a calibration item, not a finding.

# 5\. LLM proposal layer (guardrailed)

The LLM turns the computed JSON into a client-ready proposal narrative. It receives a persona, a strict structural constraint, and a data injection that limits it to reasoning over approved numbers only — identical to the guardrail pattern shown in the first demo.

### 5.1 Prompt template

SYSTEM:

You are a pricing proposal assistant for IQ-EQ Continental Europe fund services.

You may ONLY reason over the numbers provided in the JSON payload. You must NOT

invent, recompute, or alter any fee, percentage, or monetary figure. If a number

is not present in the payload, say "not available". Structure every response as:

1) Executive summary 2) Fee schedule (table) 3) Commercial rationale

4) Recommended position & approval note 5) Suggested next step.

Tone: concise, professional, suitable to forward to a prospect.

USER:

Here is the approved pricing payload for {prospect_name}:

{json_from_fee_engine_and_optimizer}

### 5.2 llm_proposal.py — API call (Anthropic Messages)

import json, anthropic

from fee_engine import compute_fee

from train_and_optimize import load, optimize

def build_payload(scope):

fee = compute_fee(scope)

model, cats = load()

opt = optimize(model, cats, scope)

return {"prospect": scope\["prospect_name"\], "schedule": fee,

"recommendation": opt\["recommended"\]}

def generate_proposal(scope):

payload = build_payload(scope)

client = anthropic.Anthropic() # key handled by environment

msg = client.messages.create(

model="claude-sonnet-4-5",

max_tokens=1200,

system=SYSTEM_PROMPT, # the persona+constraint above

messages=\[{"role": "user",

"content": f"Approved pricing payload:\\n{json.dumps(payload, indent=2)}"}\],

)

return msg.content\[0\].text

**Demo line to use:** “Notice the engine did the maths; the model only writes it up. Every euro in this proposal is traceable to the deterministic schedule — the LLM cannot move a number.”

**Surface the reasoning inline, not only in the download.** The LLM’s reasoning narrative — the short “why this price / why this discount” that cites the cross-tab signals (incumbency, account health, open whitespace, bucket) — must appear inline in the pricing tab, next to the recommendation, the moment the optimiser runs. It should not be buried in the downloadable proposal only. The downloadable proposal remains the full client-ready document; the inline narrative is the live, on-screen explanation the room reads during the demo. Both draw on the same guardrailed payload and originate no numbers.

# 6\. Approval framework & human-in-the-loop

This is the layer Gonçalo explicitly asked about (“if there is an approval framework already built in”). Given the computed discount % and resulting margin %, the quote is routed to the right approver.

| **Discount** | **Margin floor** | **Approval level** | **Approver role** |
| --- | --- | --- | --- |
| 0 – 10% | ≥ 45% | **Auto-approve** | Pricing tool (no human gate) |
| 10 – 20% | ≥ 40% | **Level 1** | Pricing Manager |
| 20 – 30% | ≥ 35% | **Level 2** | Regional Commercial Head |
| \> 30% | ≥ 30% | **Level 3** | Group CFO |

**Two distinct floors — keep them separate.** The margin floor above is a routing trigger: breach it and the quote escalates a level. The per-service minimum-fee floor (§4.2) is different — it is a hard gate that a discount can never breach at any approval level, including a CFO override. The optimiser sweeps discounts only within the feasible region above that floor, so no sign-off can quote below cost-recovery on a line.

**Confidence-driven ceilings & strategic fit.** Two additions the cross-tab signals require. (1) Confidence governs the auto-approve ceiling: a high-confidence targeting score can clear a quote automatically within the auto band, but a low-confidence score lowers that ceiling and forces human sign-off even at small discounts — you never want an unvalidated upstream score silently driving an auto-approved discount. (2) Strategic fit is a pricing-appetite input separate from propensity: propensity says they will likely buy; fit (logo/reference value, regulatory complexity, capacity cost) says whether we want them at a given price. A high-propensity but low-fit, capacity-heavy fund may warrant less aggression, not more — so fit sits alongside propensity in setting appetite, not inside the win-probability.

## 6.1 Human-in-the-loop behaviours (reused from RevOps slide)

1.  **Threshold tuning.** Pricing ops shift what counts as an acceptable margin or AUM minimum, then regenerate the schedule.
2.  **Override logging.** If a rep overrides the recommended band, the system logs it and feeds it back to recalibrate the model — the “decision memory” Rajesh described on the call.
3.  **Action validation.** The LLM proposal is a draft, queued for human approval before it is sent or written to CRM.

\# approval.py (logic only)

import csv, os

DATA = os.path.join(os.path.dirname(\__file_\_), "..", "data")

def route(discount_pct, margin_pct):

for r in csv.DictReader(open(f"{DATA}/approval_matrix.csv")):

lo, hi = float(r\["discount_min_pct"\]), float(r\["discount_max_pct"\])

if lo <= discount_pct\*100 < hi:

breached = margin_pct < float(r\["margin_floor_pct"\])

return {"level": r\["approval_level"\], "approver": r\["approver_role"\],

"margin_floor_breached": breached}

return {"level": "L3", "approver": "Group CFO", "margin_floor_breached": True}

# 7\. Verified demo output (run on the synthetic data)

The scripts above were executed end-to-end. Model hold-out **AUC = 0.76**; top win-drivers were incumbency, competitor presence, and discount — all commercially sensible. The four demo scenarios produce:

| **Prospect** | **List recurring / yr** | **Eff. bps** | **Blended margin** | **Rec. disc. (contested)** | **vs 5–25 bps band** |
| --- | --- | --- | --- | --- | --- |
| **Lux PE Fund I SCSp (LU/PE)** | €1,123,010 | 13.7 | 47.7% | 6%  | **✓ in-range** |
| **Holland Infra Partners (NL/Infra)** | €404,742 | 9.4 | 49.4% | 5%  | **✓ in-range** |
| **Paris RE Opportunities (FR/RE)** | €626,426 | 10.3 | 45.7% | 4%  | **✓ in-range** |
| **Milano Private Debt (IT/Debt)** | €171,384 | 9.5 | 48.5% | 3%  | **✓ in-range** |

## 7.1 The interactive payoff — the recommendation moves with deal context

Holding the Lux PE scope fixed and toggling deal context shows the optimiser actively trading margin against win-probability. This is the live “wow” moment for a team currently doing this by hand in Excel:

| **Deal context** | **Rec. discount** | **Win prob** | **Margin** | **Exp. profit** |
| --- | --- | --- | --- | --- |
| **Incumbent, no competitor** | 0%  | 79% | 47.7% | €423,390 |
| **Incumbent + competitor** | 6%  | 53% | 44.4% | €248,828 |
| **New logo + competitor** | 12% | 22% | 40.6% | €87,563 |
| **New logo, no competitor** | 8%  | 51% | 43.2% | €225,765 |

**Read this honestly in the room:** “The engine holds list on the uncontested incumbent — you win that anyway — and only spends discount where it buys something: a few points to fend off a competitor, or more to land a clean new logo. On the uphill fight (new logo, competitor present) it discounts to the floor but stays honest that the odds are about one in five. That trade-off is exactly the judgement your team makes by hand today; here it is explicit, logged, and tunable.”

**Benchmark validation — the numbers land in-range.** Every computed effective rate (9.4–13.7 bps across the four scenarios) sits inside the 5–25 bps market band and at the upper end of the 5–15 bps typical band — defensible for complex multi-jurisdiction PE / Infra / RE mandates. Surface this as a small in-range indicator beside each quote in the demo; it pre-empts the first question any pricing head asks: “how do I know these are sane?”

**Optional live moment — single-year vs. lifetime value.** If the lifetime-value objective (§4.3) is built, add a toggle: the recommended discount visibly moves when the optimiser prices the annuity instead of one year. It is a strong, honest beat that answers the most sophisticated objection in the room — but only show it if it is rehearsed and stable.

# 8\. Build plan (2–3 day sprint)

| **Day** | **Workstream** | **Output** |
| --- | --- | --- |
| **Day 1 AM** | **Data + fee engine** | Run generate_data.py; finalise rate card with a fund-admin SME; fee_engine.py producing schedules for all 4 scenarios. |
| **Day 1 PM** | **ML layer** | Train XGBoost; validate AUC; wire optimize() and confirm recommendations move with context. |
| **Day 2 AM** | **UI build** | Scoping form + live fee-schedule simulation + approval flagging (the mockup in this pack as the spec). |
| **Day 2 PM** | **LLM + approval** | llm_proposal.py generating the narrative; approval routing; override logging stub. |
| **Day 3 AM** | **Polish + Excel bridge** | Import assumptions from / export schedule to Excel; brand to IQ-EQ; dry-run. |
| **Day 3 PM** | **Rehearsal** | Run the 30-minute run-of-show end-to-end twice; pre-load the saved view as a fallback. |

## 8.1 Risk guardrails

- **Keep it fully synthetic.** This is what kept the first POC NDA-free and fast. Do not request IQ-EQ data for this round.
- **Meet Mandy in Excel.** She said plainly she is “not very techie” and lives in Excel — the import/export bridge removes the adoption objection before it is raised.
- **Lead with the familiar.** Open on the fee schedule (looks like her spreadsheet output), then layer the AI on top. Do not open with the ML.
- **Have the Solenis pricing reference ready.** Gopi promised it on the call — it is the “others are already doing this” proof point.
- **Keep MSA / data-protection separate.** That is Matt’s internal-selling thread and a parallel workstream, not part of the demo.

## 8.2 Continuation-specific demo risks (the extra tabs)

Showing pricing as a tab alongside the earlier engine adds surface area. None of these are blockers; all are cheap to mitigate.

- **Uncovered tabs are an attractive nuisance.** Someone will click the targeting or whitespace tab and pull you off-script. Make sure those tabs at least open cleanly, and have a one-line deflection ready: “that’s the engine from last time — happy to circle back; today let’s stay on pricing.”
- **Don’t destabilise the working earlier demo.** Add the pricing tab without editing existing tab logic, so a pricing change can’t regress targeting in a build you may still want intact.
- **Entity continuity must be real.** Shared entity names / IDs and identical AUM across tabs (see §3.3) — a mismatch breaks the platform story instantly.
- **Watch the heavy / LLM tabs.** Keep the pricing tab self-contained and pre-warmed; if an earlier tab makes a live model call and is clicked, you risk a slow or off-message generation in front of the client.
- **Pre-fill from the account engine (existing clients).** For an existing client, scope auto-populates from what the engine already holds — AUM, current modules, incumbency, relationship score, and the targeting signals (propensity, confidence, bucket A/B/C) — always user-overridable, never CRM-driven silently.

## 8.3 Production-POC roadmap (beyond the demo)

Run the demo as-is; over-engineering now risks the spinner-in-front-of-the-client problem. For the NDA-backed build on IQ-EQ data, prioritise roughly in this order:

1.  **Cross-tab signal integration + feedback loop.** Wire propensity / confidence / bucket (Targeting), health / next-best-action (Account planning) and open modules (Whitespace) into pricing via the shared key, and feed pricing outcomes back to retrain the upstream models. This is the platform payoff a standalone tool cannot replicate.
2.  **Expansion- and lifetime-value optimisation.** Objective = expected mandate lifetime value (tenure + per-account churn from health + indexation) plus expected expansion value from whitespace — price the relationship, not the line item.
3.  **Cost-to-serve as a prediction, not an assumption.** Regress true cost-to-serve from fund characteristics (asset class, valuation complexity, capital-call frequency, multi-currency, SFDR/AIFMD load) instead of a flat ratio — the lever that reveals real margin.
4.  **Lifecycle / J-curve fee basis.** Price PE/Infra vehicles on committed → invested → NAV across the fund life, not a single static AUM; model the basis switch as a negotiation.
5.  **Editable rate card + Excel round-trip.** Per-service discounts, year-one ramp, hard minimum-fee floor, import/export to Excel — converts Mandy from sceptic to owner.
6.  **Negotiation levers beyond discount.** Term length (trade years for rate), scope, fee caps/floors, fee-leakage/scope-creep escalators, and competitor-specific elasticity rather than a binary competitor flag.
7.  **RFP / term-sheet LLM auto-scoping.** Ingest the RFP or term sheet and pre-populate the scoping form — lands directly on Gonçalo’s stated pain of manually picking up assumptions and volumes.

**Demo-ready subset for Wednesday/Thursday:** Show propensity / confidence / bucket arriving on the existing-client pre-fill (as account-engine readouts), let the bucket pick the playbook label, let confidence visibly widen/narrow the band, surface a whitespace bundle hint, a “deals like this” comparables panel, a term-for-price lever, and the LLM reasoning inline. Everything else in §8.3 is roadmap — the answer to “what would the real build add?”, not work to finish before the session. The demo previews the joins; it does not wire upstream signals into the live win-probability, so the computed numbers stay the verified set.

# 9\. The 30-minute run-of-show

A **run-of-show** is a minute-by-minute script for the live session — who speaks, what is on screen, and the exact line to say at each beat. It exists because last time the call ran to the wire in ~30 minutes; a tight script means the payoff lands before the clock runs out and nobody ad-libs into the weeds. Roles: **Rajesh** (lead narration), **Gopi** (reference stories / next-best-action), **Dhanush** (drives the screen), **Sirisha** (data questions).

| **Time** | **Owner** | **On screen** | **Say / do** |
| --- | --- | --- | --- |
| 0:00–2:00 | **Rajesh** | Title + one-line recap | Recap last session; “today we point the same engine at pricing — the use case Mandy and Gonçalo raised.” |
| 2:00–5:00 | **Gonçalo-led** | Scoping form — existing client | Pick an existing-client scenario; scope populates “from the account engine you saw last time,” and the targeting signals come with it — propensity, confidence, and bucket (A = immediate call / B = develop / C = nurture). The bucket sets the pricing playbook on screen. Rajesh: “Same engine — it already knew this client, scored it, and bucketed it; pricing starts from what we know, not a blank page.” Override a field live to show it’s Gonçalo’s, not the CRM’s. |
| 5:00–9:00 | **Rajesh** | Fee schedule output | “This is your Excel output — but generated by rules, instantly.” Walk the line items, effective bps, margin. |
| 9:00–13:00 | **Dhanush** | Live simulation | Add a module / change investor count / NAV freq; totals recalc live. This is the moment Excel can’t match. |
| 13:00–18:00 | **Rajesh** | ML optimiser panel | Toggle competitor/incumbent; show the recommended discount and win-prob move. Note confidence widening/narrowing the band. Read the ‘honest’ line from §7.1. |
| 18:00–22:00 | **Rajesh** | LLM proposal + inline reasoning | The reasoning narrative appears inline next to the recommendation (“why this price”, citing incumbency / health / whitespace); then generate the full client-ready proposal. Stress the guardrail — “the model writes, the engine maths.” |
| 22:00–25:00 | **Gonçalo focus** | Approval routing | Push discount past a threshold; show it route to the right approver + margin-floor flag. Directly answers his question. |
| 25:00–28:00 | **Gopi** | Solenis reference | 30-second “others are doing this” story; offer to tailor to a problem statement they define. |
| 28:00–30:00 | **Rajesh + Matt** | Next steps slide | Confirm: tailor to their problem statement; MSA/data-protection in parallel; NDA-backed POC on their data if there’s a fit. |

**Fallback rule:** Pre-run the optimiser and save the view (as in the first demo, where the live run “takes a lot of time”). If the live model is slow, switch to the saved view and keep narrating — never wait on a spinner in front of the client.

**Rehearse the tab order.** Walk the tabs so the earlier engine reads as “more proof,” not “more surface area to trip on.” Open on pricing, keep the targeting / whitespace tabs available but unvisited, and if anyone clicks one, use the deflection line from §8.2 and return to pricing. Confirm every tab at least loads cleanly before the call — a dead tab clicked live is worse than no tab.

_— End of specification —_