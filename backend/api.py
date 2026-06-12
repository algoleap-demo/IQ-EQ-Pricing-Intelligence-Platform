"""
FastAPI Backend for IQ-EQ Pricing Intelligence Copilot.

Exposes endpoints:
  - POST /ask          → Main copilot query endpoint
  - GET  /mandates     → List all mandates from CSV
  - GET  /health       → Health check

Follows Section 7, Step 12 of the spec.
"""

import os
import sys
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# Add backend to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from backend.copilot import ask_copilot

app = FastAPI(
    title="IQ-EQ Pricing Intelligence Copilot",
    description="AI-powered pricing intelligence for fund administration mandates",
    version="1.0.0",
)

# CORS for local React development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "New", "copilot_mandates.csv")


class QueryRequest(BaseModel):
    """Request body for /ask endpoint."""
    query: str


class QueryResponse(BaseModel):
    """Response body for /ask endpoint."""
    answer: str
    mandates_used: list
    confidence: float
    query_type: str


@app.get("/")
async def root():
    """Root endpoint providing basic API info."""
    return {
        "name": "IQ-EQ Pricing Intelligence Copilot API",
        "status": "online",
        "docs_url": "/docs",
        "endpoints": ["/ask", "/mandates", "/health"]
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "iqeq-pricing-copilot"}


@app.post("/ask", response_model=QueryResponse)
async def ask(request: QueryRequest):
    """
    Main copilot query endpoint.

    Accepts a natural language query, classifies intent, retrieves
    comparable mandates, and generates a grounded AI response.
    """
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    try:
        result = ask_copilot(request.query)
        return QueryResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Copilot error: {str(e)}")


@app.get("/mandates")
async def list_mandates():
    """
    List all mandates from the CSV dataset.
    Used by the Mandate Explorer UI tab.
    """
    try:
        df = pd.read_csv(CSV_PATH)
        return {"mandates": df.to_dict(orient="records"), "total": len(df)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading mandates: {str(e)}")
