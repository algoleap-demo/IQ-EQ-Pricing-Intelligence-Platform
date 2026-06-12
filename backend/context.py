"""
Context Assembly Module for IQ-EQ Pricing Copilot.

Converts retrieved mandate records into a clean, structured text block
for injection into the LLM prompt. Follows Section 7, Step 9 of the spec.

Max output: ~800 tokens.
"""

import tiktoken


def assemble_context(mandates: list[dict], max_tokens: int = 800) -> str:
    """
    Convert a list of mandate dicts into a formatted text block for LLM context.

    Args:
        mandates: List of mandate dictionaries from retrieval.
        max_tokens: Maximum token count for the assembled context.

    Returns:
        Formatted string of mandate records, truncated to fit within max_tokens.
    """
    try:
        enc = tiktoken.encoding_for_model("gpt-4o")
    except Exception:
        enc = tiktoken.get_encoding("cl100k_base")

    blocks = []
    for i, m in enumerate(mandates, 1):
        block = (
            f"--- Mandate {i} ---\n"
            f"ID: {m.get('mandate_id', 'N/A')}\n"
            f"Fund: {m.get('fund_name', 'N/A')}\n"
            f"Type: {m.get('fund_type', 'N/A')}\n"
            f"Domicile: {m.get('domicile', 'N/A')}\n"
            f"AUM: ${m.get('aum_usd_m', 'N/A')}M\n"
            f"Share Classes: {m.get('share_classes', 'N/A')}\n"
            f"Regulatory Scope: {m.get('regulatory_scope', 'N/A')}\n"
            f"Services: {m.get('services', 'N/A')}\n"
            f"Complexity Score: {m.get('complexity_score', 'N/A')}\n"
            f"Fee: {m.get('fee_bps', 'N/A')} bps\n"
            f"Outcome: {m.get('outcome', 'N/A')}\n"
            f"Loss Reason: {m.get('loss_reason', 'N/A')}\n"
            f"RM: {m.get('rm_name', 'N/A')}\n"
            f"Similarity: {m.get('similarity_score', 'N/A')}\n"
        )
        blocks.append(block)

    # Assemble and truncate to max_tokens
    full_context = "\n".join(blocks)
    tokens = enc.encode(full_context)

    if len(tokens) <= max_tokens:
        return full_context

    # Truncate by removing last mandates until under limit
    truncated = full_context
    while len(enc.encode(truncated)) > max_tokens and blocks:
        blocks.pop()
        truncated = "\n".join(blocks)
        if blocks:
            truncated += f"\n\n(Showing {len(blocks)} of {len(mandates)} comparable mandates due to context limits)"

    return truncated


def format_mandate_table(mandates: list[dict]) -> str:
    """
    Format mandates as a simple text table for display in responses.

    Args:
        mandates: List of mandate dicts.

    Returns:
        Formatted table string.
    """
    if not mandates:
        return "No matching mandates found."

    header = f"{'ID':<8} {'Fund Name':<35} {'Type':<6} {'Domicile':<12} {'AUM ($M)':<10} {'Fee (bps)':<10} {'Score':<6} {'Outcome':<8}"
    separator = "-" * len(header)
    rows = [header, separator]

    for m in mandates:
        row = (
            f"{str(m.get('mandate_id', '')):<8} "
            f"{str(m.get('fund_name', '')):<35} "
            f"{str(m.get('fund_type', '')):<6} "
            f"{str(m.get('domicile', '')):<12} "
            f"{str(m.get('aum_usd_m', '')):<10} "
            f"{str(m.get('fee_bps', '')):<10} "
            f"{str(m.get('complexity_score', '')):<6} "
            f"{str(m.get('outcome', '')):<8}"
        )
        rows.append(row)

    return "\n".join(rows)
