"""
Intent Classification Module for IQ-EQ Pricing Copilot.

Classifies user queries into one of five query types using keyword matching
with LLM fallback (Section 7, Step 8 of the spec).

Query types:
  - FEE_RECOMMENDATION
  - COMPARABLE_SEARCH
  - PORTFOLIO_REPRICING
  - EXCEPTION_GOVERNANCE
  - EXECUTIVE_SUMMARY
"""

import os
import re
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

VALID_INTENTS = [
    "FEE_RECOMMENDATION",
    "COMPARABLE_SEARCH",
    "PORTFOLIO_REPRICING",
    "EXCEPTION_GOVERNANCE",
    "EXECUTIVE_SUMMARY",
    "GENERAL_QUESTION",
]

# Keyword patterns for fast classification (checked before LLM)
KEYWORD_RULES = [
    {
        "intent": "FEE_RECOMMENDATION",
        "patterns": [
            r"what should we charge",
            r"recommend.*fee",
            r"reasonable fee",
            r"how much.*charge",
            r"pricing.*for.*fund",
            r"what.*fee.*for",
        ],
    },
    {
        "intent": "COMPARABLE_SEARCH",
        "patterns": [
            r"show me all",
            r"list.*mandates",
            r"find.*mandates",
            r"comparable.*mandates",
            r"mandates.*above",
            r"mandates.*below",
            r"mandates.*priced",
        ],
    },
    {
        "intent": "PORTFOLIO_REPRICING",
        "patterns": [
            r"under.?priced",
            r"over.?priced",
            r"repricing",
            r"reprice",
            r"gap.*fee",
            r"fee.*gap",
            r"most.*priced.*relative",
        ],
    },
    {
        "intent": "EXCEPTION_GOVERNANCE",
        "patterns": [
            r"relationship manager",
            r"discount rate",
            r"exception",
            r"governance",
            r"lost despite",
            r"deviation",
            r"who.*approved",
        ],
    },
    {
        "intent": "EXECUTIVE_SUMMARY",
        "patterns": [
            r"summary",
            r"overview",
            r"health.*check",
            r"pricing health",
            r"executive",
            r"book.*report",
            r"portfolio.*summary",
        ],
    },
    {
        "intent": "GENERAL_QUESTION",
        "patterns": [
            r"\bhi\b",
            r"\bhello\b",
            r"\bhey\b",
            r"who are you",
            r"what can you do",
            r"capabilities",
            r"help",
        ],
    },
]


def classify_query_keywords(query: str) -> str | None:
    """
    Attempt to classify query using keyword patterns.

    Args:
        query: User's natural language query.

    Returns:
        Intent string if matched, None otherwise.
    """
    lower = query.lower()
    for rule in KEYWORD_RULES:
        for pattern in rule["patterns"]:
            if re.search(pattern, lower):
                return rule["intent"]
    return None


def classify_query_llm(query: str) -> str:
    """
    Classify query using Azure OpenAI LLM as a fallback.

    Args:
        query: User's natural language query.

    Returns:
        Intent string (one of VALID_INTENTS).
    """
    client = AzureOpenAI(
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview"),
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    )

    response = client.chat.completions.create(
        model=os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-5.4"),
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an intent classifier. Classify the user's query into exactly one of these categories:\n"
                    "- FEE_RECOMMENDATION: User wants a fee recommendation for a new or hypothetical mandate.\n"
                    "- COMPARABLE_SEARCH: User wants to search/filter existing mandates by criteria.\n"
                    "- PORTFOLIO_REPRICING: User wants to identify under-priced or over-priced mandates.\n"
                    "- EXCEPTION_GOVERNANCE: User asks about discount patterns, RM behavior, or lost mandates.\n"
                    "- EXECUTIVE_SUMMARY: User wants a summary or overview of a book/portfolio.\n"
                    "- GENERAL_QUESTION: User asks a general question, greeting, or asks about your capabilities.\n\n"
                    "Respond with ONLY the category name, nothing else."
                ),
            },
            {"role": "user", "content": query},
        ],
        max_completion_tokens=20,
        temperature=0.0,
    )

    result = response.choices[0].message.content.strip().upper()

    # Validate
    for intent in VALID_INTENTS:
        if intent in result:
            return intent

    return "FEE_RECOMMENDATION"  # Safe default


def classify_query(query: str) -> str:
    """
    Classify a user query into one of five intent types.
    Uses keyword matching first, falls back to LLM if no keyword match.

    Args:
        query: User's natural language query.

    Returns:
        Intent string: FEE_RECOMMENDATION, COMPARABLE_SEARCH,
        PORTFOLIO_REPRICING, EXCEPTION_GOVERNANCE, EXECUTIVE_SUMMARY,
        or GENERAL_QUESTION.
    """
    # Clean up whitespace/newlines
    query = query.strip()
    
    # Try keyword classification first (fast, free)
    intent = classify_query_keywords(query)
    if intent:
        return intent

    # Fall back to LLM classification
    try:
        return classify_query_llm(query)
    except Exception as e:
        print(f"LLM classification failed: {e}")
        return "FEE_RECOMMENDATION"
