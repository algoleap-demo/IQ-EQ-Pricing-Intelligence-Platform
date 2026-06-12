"""
Retrieval Module for IQ-EQ Pricing Copilot.

Provides semantic similarity search over the mandate knowledge base
using Pinecone vector store and sentence-transformers embeddings.
"""

import os
from dotenv import load_dotenv
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
INDEX_NAME = "iqeq-mandates"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Lazy-loaded singletons
_model = None
_index = None


def _get_model():
    """Lazy-load the sentence-transformers model."""
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


def _get_index():
    """Lazy-load the Pinecone index connection."""
    global _index
    if _index is None:
        pc = Pinecone(api_key=PINECONE_API_KEY)
        _index = pc.Index(INDEX_NAME)
    return _index


def retrieve_comparable_mandates(query: str, top_k: int = 8, filters: dict = None) -> list[dict]:
    """
    Retrieve the most comparable mandates for a given query using vector similarity.

    Args:
        query: Natural language query string.
        top_k: Number of results to return (default 8).
        filters: Optional Pinecone metadata filters (e.g., {"fund_type": {"$eq": "PE"}}).

    Returns:
        List of dicts, each containing mandate metadata and similarity score,
        sorted by similarity descending.
    """
    model = _get_model()
    index = _get_index()

    # Embed the query
    query_embedding = model.encode(query).tolist()

    # Query Pinecone
    query_params = {
        "vector": query_embedding,
        "top_k": top_k,
        "include_metadata": True,
    }
    if filters:
        query_params["filter"] = filters

    results = index.query(**query_params)

    # Format results
    mandates = []
    for match in results.get("matches", []):
        mandate = dict(match.get("metadata", {}))
        mandate["similarity_score"] = round(match.get("score", 0), 4)
        mandate["mandate_id"] = match.get("id", mandate.get("mandate_id", ""))
        mandates.append(mandate)

    return mandates


def retrieve_filtered_mandates(
    fund_type: str = None,
    domicile: str = None,
    aum_min: float = None,
    aum_max: float = None,
    fee_max: float = None,
    fee_min: float = None,
    outcome: str = None,
    top_k: int = 50,
) -> list[dict]:
    """
    Retrieve mandates using structured metadata filters on Pinecone.

    Args:
        fund_type: Filter by fund type (e.g., "PE", "PD").
        domicile: Filter by domicile (e.g., "Luxembourg").
        aum_min: Minimum AUM in USD millions.
        aum_max: Maximum AUM in USD millions.
        fee_max: Maximum fee in basis points.
        fee_min: Minimum fee in basis points.
        outcome: Filter by outcome (e.g., "Won", "Lost").
        top_k: Max results to return.

    Returns:
        List of matching mandate dicts.
    """
    filters = {}

    if fund_type:
        filters["fund_type"] = {"$eq": fund_type}
    if domicile:
        filters["domicile"] = {"$eq": domicile}
    if outcome:
        filters["outcome"] = {"$eq": outcome}

    # Numeric range filters
    aum_filter = {}
    if aum_min is not None:
        aum_filter["$gte"] = aum_min
    if aum_max is not None:
        aum_filter["$lte"] = aum_max
    if aum_filter:
        filters["aum_usd_m"] = aum_filter

    fee_filter = {}
    if fee_min is not None:
        fee_filter["$gte"] = fee_min
    if fee_max is not None:
        fee_filter["$lte"] = fee_max
    if fee_filter:
        filters["fee_bps"] = fee_filter

    # Build a generic query for the filter search
    query_text = f"{fund_type or 'fund'} {domicile or ''} mandate"
    return retrieve_comparable_mandates(query_text, top_k=top_k, filters=filters if filters else None)
