"""
Mandate Embedding & Pinecone Upsert Module.

Generates text embeddings for each mandate using sentence-transformers (local, free)
and upserts them into a Pinecone index for semantic similarity search.
"""

import os
import sys
import time
import pandas as pd
from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec
from sentence_transformers import SentenceTransformer

# Load .env from the project root
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
INDEX_NAME = "iqeq-mandates"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # 384 dimensions, fast and free
EMBEDDING_DIM = 384


def build_mandate_text(row: dict) -> str:
    """
    Build a text representation of a mandate for embedding.
    Follows the format specified in Section 7, Step 5 of the spec.

    Args:
        row: Dictionary of mandate fields.

    Returns:
        Formatted text string for embedding.
    """
    return (
        f"{row.get('fund_type', '')} fund domiciled in {row.get('domicile', '')}, "
        f"AUM ${row.get('aum_usd_m', '')}M, "
        f"{row.get('share_classes', '')} share classes, "
        f"regulatory scope: {row.get('regulatory_scope', 'none')}, "
        f"services: {row.get('services', 'none')}, "
        f"complexity score: {row.get('complexity_score', '')}, "
        f"fee: {row.get('fee_bps', '')}bps, "
        f"outcome: {row.get('outcome', '')}. "
        f"{row.get('notes', '')}"
    )


def create_index_if_not_exists(pc: Pinecone):
    """
    Create the Pinecone index if it doesn't already exist.

    Args:
        pc: Initialized Pinecone client.
    """
    existing = [idx.name for idx in pc.list_indexes()]
    if INDEX_NAME not in existing:
        print(f"Creating Pinecone index '{INDEX_NAME}' (dim={EMBEDDING_DIM}, metric=cosine)...")
        pc.create_index(
            name=INDEX_NAME,
            dimension=EMBEDDING_DIM,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1"),
        )
        # Wait for index to be ready
        print("Waiting for index to initialize...")
        time.sleep(10)
        print("Index created successfully.")
    else:
        print(f"Index '{INDEX_NAME}' already exists.")


def embed_and_upsert(csv_path: str):
    """
    Load mandates from CSV, generate embeddings, and upsert to Pinecone.

    Args:
        csv_path: Path to the copilot_mandates.csv file.
    """
    if not PINECONE_API_KEY:
        print("ERROR: PINECONE_API_KEY not found in .env")
        sys.exit(1)

    # Load CSV
    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} mandates from {csv_path}")

    # Initialize Pinecone
    pc = Pinecone(api_key=PINECONE_API_KEY)
    create_index_if_not_exists(pc)
    index = pc.Index(INDEX_NAME)

    # Load embedding model
    print(f"Loading embedding model: {EMBEDDING_MODEL}...")
    model = SentenceTransformer(EMBEDDING_MODEL)

    # Build text representations
    texts = []
    metadata_list = []
    ids = []

    for _, row in df.iterrows():
        row_dict = row.to_dict()
        text = build_mandate_text(row_dict)
        texts.append(text)
        ids.append(row_dict["mandate_id"])

        # Clean metadata values — Pinecone requires no NaN
        md = {}
        for key in ["mandate_id", "fund_name", "fund_type", "domicile", "outcome",
                     "loss_reason", "services", "regulatory_scope", "investor_base",
                     "rm_name", "notes"]:
            val = row_dict.get(key, "")
            md[key] = str(val) if pd.notna(val) else ""

        for key in ["aum_usd_m", "fee_bps", "complexity_score", "annual_fee_usd"]:
            val = row_dict.get(key, 0)
            md[key] = float(val) if pd.notna(val) else 0.0

        for key in ["share_classes", "reg_count", "service_count", "currency_count"]:
            val = row_dict.get(key, 0)
            md[key] = int(val) if pd.notna(val) else 0

        metadata_list.append(md)

    # Generate embeddings
    print(f"Generating embeddings for {len(texts)} mandates...")
    embeddings = model.encode(texts, show_progress_bar=True)

    # Upsert in batches of 50
    batch_size = 50
    for i in range(0, len(ids), batch_size):
        batch = []
        for j in range(i, min(i + batch_size, len(ids))):
            batch.append({
                "id": ids[j],
                "values": embeddings[j].tolist(),
                "metadata": metadata_list[j],
            })
        index.upsert(vectors=batch)
        print(f"  Upserted batch {i // batch_size + 1} ({len(batch)} vectors)")

    # Wait a moment for index to update
    time.sleep(2)

    # Verify
    stats = index.describe_index_stats()
    print(f"\nDone! Pinecone index stats: {stats}")


if __name__ == "__main__":
    # Default CSV path
    csv_path = os.path.join(os.path.dirname(__file__), "..", "data", "New", "copilot_mandates.csv")
    if len(sys.argv) > 1:
        csv_path = sys.argv[1]
    embed_and_upsert(csv_path)
