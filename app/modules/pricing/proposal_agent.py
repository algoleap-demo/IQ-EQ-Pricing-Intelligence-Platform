"""Layer 5: LLM Client Proposal & Reasoning (Azure OpenAI + Heuristic Fallback)."""

import os
import sys
import json
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".env"))

def _get_llm_client():
    """Get Azure OpenAI client if credentials are configured."""
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    if not api_key or not endpoint:
        return None
    try:
        return AzureOpenAI(
            api_key=api_key,
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview"),
            azure_endpoint=endpoint,
        )
    except Exception as e:
        print(f"Error creating Azure OpenAI client in proposal_agent: {e}")
        return None

def _call_llm(system_prompt: str, user_prompt: str) -> str:
    """Call Azure OpenAI with system and user prompts."""
    client = _get_llm_client()
    if not client:
        raise ValueError("LLM client not configured")
    response = client.chat.completions.create(
        model=os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-5.4"),
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.7,
        max_completion_tokens=500,
    )
    return response.choices[0].message.content.strip()

async def generate_proposal_narrative(scope_inputs: dict, fee_results: dict, opt_results: dict) -> dict:
    """
    Generates dynamic internal reasoning and a client proposal snippet using Azure OpenAI if configured,
    otherwise falls back to heuristics.
    """
    name = scope_inputs.get("name", "Nordic Horizon Wealth")
    aum = float(scope_inputs.get("aum", 0))
    jurisdiction = scope_inputs.get("jurisdiction", "LU")
    fund_type = scope_inputs.get("fund_type", "PE")
    ents = int(scope_inputs.get("entities", 1))
    invs = int(scope_inputs.get("investors", 1))
    is_complex = scope_inputs.get("is_complex", False)
    
    total_fee = fee_results.get("total_fee_eur", 0)
    base_margin = fee_results.get("blended_margin_pct", 0)
    
    rec_discount = opt_results.get("recommended_discount_pct", 0)
    rec_win_prob = opt_results.get("recommended_win_prob", 0)
    rec_fee = opt_results.get("recommended_fee_eur", 0)
    rec_margin = opt_results.get("recommended_margin_pct", 0)
    
    incumbent = scope_inputs.get("incumbent", False)
    competitor = scope_inputs.get("competitor", False)
    
    services_list = ", ".join(scope_inputs.get("modules", ["Fund Admin"]))
    
    # Try calling Azure OpenAI
    client = _get_llm_client()
    if client:
        try:
            internal_sys = (
                "You are the IQ-EQ Pricing Director. Write a concise, professional internal commercial rationale "
                "for the deal team explaining why this pricing works. Analyze the recommended discount, margin, "
                "win probability, competitor context, and complexity. Keep it to 2-3 sentences."
            )
            internal_user = (
                f"Prospect Name: {name}\n"
                f"Fund Type: {fund_type}, Jurisdiction: {jurisdiction}\n"
                f"AUM: EUR {aum}M, Entities: {ents}, Investors: {invs}\n"
                f"Complexity: {'Complex structure' if is_complex else 'Standard structure'}\n"
                f"Base margin before discount: {base_margin}%\n"
                f"Recommended discount: {rec_discount}%\n"
                f"Recommended win probability: {rec_win_prob * 100}%\n"
                f"Recommended fee after discount: EUR {rec_fee:,.0f}/year\n"
                f"Recommended margin after discount: {rec_margin}%\n"
                f"Context: {'Incumbent' if incumbent else ''} {'Competitor present' if competitor else ''}"
            )
            
            client_sys = (
                "You are the IQ-EQ Commercial Director. Write a concise, polished, client-facing executive summary "
                "of our commercial proposal. Be warm, professional, and emphasize our tailored service framework, "
                "the value we bring, and highlight the key metrics like recurring fee. Do not mention internal "
                "details like margins or win probabilities. Keep it to 3-4 sentences."
            )
            client_user = (
                f"Client Name: {name}\n"
                f"Fund Type: {fund_type}, Jurisdiction: {jurisdiction}\n"
                f"AUM: EUR {aum}M, Entities: {ents}\n"
                f"Services scope: {services_list}\n"
                f"Proposed annual recurring fee: EUR {rec_fee:,.0f}"
            )
            
            internal_rationale = _call_llm(internal_sys, internal_user)
            client_executive_summary = _call_llm(client_sys, client_user)
            
            return {
                "internal_rationale": internal_rationale,
                "client_executive_summary": client_executive_summary
            }
        except Exception as e:
            print(f"Error calling LLM in proposal_agent: {e}. Falling back to heuristic.")

    # Fallback heuristic
    internal_rationale = (
        f"Recommended discount of {rec_discount}% optimizes expected profit by maintaining a "
        f"{round(rec_win_prob * 100)}% win probability for {name} ({fund_type} fund, {jurisdiction}). "
        f"The blended margin of {rec_margin}% exceeds our commercial floor of 40%. "
    )
    if is_complex:
        internal_rationale += "Pricing includes a 35% complexity markup due to multiple SPV structures."
    else:
        internal_rationale += "Standard pricing template applied without structure complexity premiums."
        
    client_executive_summary = (
        f"We are pleased to submit our commercial proposal for {name}. Based on a fund size of "
        f"EUR {aum:,.0f}M with {ents} entities, we propose a tailored investor service suite covering "
        f"{services_list}. Our proposed recurring fee is EUR {rec_fee:,.0f} per annum, reflecting the scale of the "
        f"mandate while maintaining a dedicated service framework."
    )
    
    return {
        "internal_rationale": internal_rationale,
        "client_executive_summary": client_executive_summary
    }
