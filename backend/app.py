# backend/app.py
"""
Finance RAG POC - FastAPI Backend
Main entry point for the RAG system
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import logging
from typing import Optional
import sqlite3
import time
import uuid

import requests
import anthropic
from dotenv import load_dotenv

load_dotenv()

from backend.retrieval import search as vector_search

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="Finance RAG API",
    description="Retrieval-augmented generation for financial analysis",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["localhost:3000", "127.0.0.1:3000", "*"],  # Tighten in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# Configuration
# ============================================================================

class Config:
    """Configuration from environment variables"""
    DB_PATH = os.getenv("DB_PATH", "data/public_kb.db")
    OLLAMA_ENDPOINT = os.getenv("OLLAMA_ENDPOINT", "http://localhost:11434/api")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
    LLM_MODEL = os.getenv("LLM_MODEL", "mistral")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    USE_CLAUDE = os.getenv("USE_CLAUDE", "false").lower() == "true"

config = Config()

# ============================================================================
# Pydantic Models
# ============================================================================

class QueryRequest(BaseModel):
    """User query request"""
    query: str
    ticker_filter: Optional[list[str]] = None
    doc_type_filter: Optional[list[str]] = None
    date_range: Optional[dict] = None

class ChunkResponse(BaseModel):
    """Single retrieved chunk"""
    text: str
    document: dict
    relevance_score: float
    metadata: Optional[dict] = None

class ChatResponse(BaseModel):
    """Chat response with answer + sources"""
    answer: str
    sources: list[dict]
    chunks_retrieved: int
    retrieval_time: float
    generation_time: float
    conversation_id: str

class StatusResponse(BaseModel):
    """System status"""
    status: str
    documents: int
    chunks: int
    embedded_chunks: int
    ready: bool
    message: str

# ============================================================================
# Database Functions
# ============================================================================

def get_db():
    """Get database connection"""
    try:
        conn = sqlite3.connect(config.DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as e:
        logger.error(f"Database connection error: {e}")
        return None

def get_document_count():
    """Get total documents in database"""
    conn = get_db()
    if not conn:
        return 0
    try:
        count = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
        conn.close()
        return count
    except:
        return 0

def get_chunk_count():
    """Get total chunks in database"""
    conn = get_db()
    if not conn:
        return 0
    try:
        count = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
        conn.close()
        return count
    except:
        return 0

def get_embedded_count():
    """Get count of embedded chunks"""
    conn = get_db()
    if not conn:
        return 0
    try:
        count = conn.execute(
            "SELECT COUNT(*) FROM chunks WHERE embedding IS NOT NULL"
        ).fetchone()[0]
        conn.close()
        return count
    except:
        return 0

# ============================================================================
# Retrieval Functions
# ============================================================================

def retrieve_chunks(
    query: str,
    k: int = 5,
    ticker_filter: list[str] = None,
    doc_type_filter: list[str] = None,
    date_range: dict = None
) -> tuple[list[dict], float]:
    """Retrieve relevant chunks using hybrid vector + BM25 search."""
    start_time = time.time()

    results = vector_search(
        query=query,
        k=k,
        ticker_filter=ticker_filter,
        doc_type_filter=doc_type_filter,
        date_range=date_range,
    )

    chunks = [
        {
            "text": r["chunk_text"],
            "document": r["document"],
            "relevance_score": r["relevance_score"],
            "metadata": r.get("metadata", {}),
        }
        for r in results
    ]

    retrieval_time = time.time() - start_time
    return chunks, retrieval_time

# ============================================================================
# LLM Functions
# ============================================================================

SYSTEM_PROMPT = """You are a financial analyst. Answer questions about companies,
markets, and economics using ONLY the provided context.

RULES:
1. Ground ALL statements in retrieved data (cite sources)
2. Include specific numbers with their source (e.g., "Apple 10-K 2024")
3. If data is missing, explicitly say so
4. Compare metrics across periods if analyzing trends
5. Highlight anomalies or risks
6. For stock questions, include fundamentals + technical data if available
7. Be concise but comprehensive"""

# Conversation history store
conversations: dict[str, list[dict]] = {}


def generate_answer(
    query: str,
    retrieved_chunks: list[dict],
    conversation_id: str | None = None,
) -> tuple[str, float, str]:
    """
    Generate answer using LLM based on retrieved chunks.
    Returns (answer_text, generation_time, conversation_id).
    """
    start_time = time.time()

    context = "\n\n---\n\n".join([c["text"] for c in retrieved_chunks])

    user_message = f"Context:\n{context}\n\nQuestion: {query}"

    # Build message history
    conv_id = conversation_id or str(uuid.uuid4())[:8]
    history = conversations.get(conv_id, [])

    messages = history[-10:] + [{"role": "user", "content": user_message}]

    if config.USE_CLAUDE and config.ANTHROPIC_API_KEY:
        answer = _generate_claude(messages)
    else:
        answer = _generate_ollama(messages)

    # Store conversation turn
    history.append({"role": "user", "content": query})
    history.append({"role": "assistant", "content": answer})
    conversations[conv_id] = history[-20:]  # Keep last 10 turns

    generation_time = time.time() - start_time
    return answer, generation_time, conv_id


def _generate_claude(messages: list[dict]) -> str:
    """Generate using Claude API."""
    try:
        client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=messages,
        )
        return response.content[0].text
    except Exception as e:
        logger.error(f"Claude API error: {e}")
        return f"Error generating answer: {e}"


def _generate_ollama(messages: list[dict]) -> str:
    """Generate using local Ollama."""
    try:
        resp = requests.post(
            f"{config.OLLAMA_ENDPOINT}/chat",
            json={
                "model": config.LLM_MODEL,
                "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + messages,
                "stream": False,
            },
            timeout=120,
        )
        resp.raise_for_status()
        return resp.json().get("message", {}).get("content", "No response from LLM")
    except Exception as e:
        logger.error(f"Ollama error: {e}")
        return f"Error generating answer (is Ollama running?): {e}"

# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok"}

@app.get("/status", response_model=StatusResponse)
async def status():
    """Get system status"""
    doc_count = get_document_count()
    chunk_count = get_chunk_count()
    embedded_count = get_embedded_count()
    
    ready = embedded_count > 0
    status_msg = "Ready" if ready else "Initializing... embed data first"
    
    return StatusResponse(
        status="ok" if ready else "initializing",
        documents=doc_count,
        chunks=chunk_count,
        embedded_chunks=embedded_count,
        ready=ready,
        message=status_msg
    )

@app.post("/ask", response_model=ChatResponse)
async def ask(request: QueryRequest):
    """
    Main RAG endpoint: retrieve + generate answer
    """
    try:
        # Step 1: Retrieve relevant chunks
        chunks, retrieval_time = retrieve_chunks(
            query=request.query,
            k=5,
            ticker_filter=request.ticker_filter,
            doc_type_filter=request.doc_type_filter,
            date_range=request.date_range
        )
        
        if not chunks:
            return ChatResponse(
                answer="I don't have relevant financial data to answer that question.",
                sources=[],
                chunks_retrieved=0,
                retrieval_time=retrieval_time,
                generation_time=0,
                conversation_id="none"
            )
        
        # Step 2: Generate answer using LLM
        answer, generation_time, conv_id = generate_answer(
            query=request.query,
            retrieved_chunks=chunks,
        )
        
        # Step 3: Extract source information
        sources = [
            {
                "title": c["document"].get("title", "Unknown"),
                "ticker": c["document"].get("ticker", "N/A"),
                "date": c["document"].get("date", "Unknown"),
                "source": c["document"].get("source", "Unknown"),
                "relevance_score": c.get("relevance_score", 0)
            }
            for c in chunks[:3]  # Top 3 sources
        ]
        
        return ChatResponse(
            answer=answer,
            sources=sources,
            chunks_retrieved=len(chunks),
            retrieval_time=round(retrieval_time, 2),
            generation_time=round(generation_time, 2),
            conversation_id=conv_id
        )
    
    except Exception as e:
        logger.error(f"Error in /ask: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/search")
async def search(
    query: str,
    k: int = 5,
    ticker: Optional[str] = None
):
    """
    Debug endpoint: raw vector search
    """
    try:
        ticker_filter = [ticker] if ticker else None
        chunks, retrieval_time = retrieve_chunks(
            query=query,
            k=k,
            ticker_filter=ticker_filter
        )
        
        return {
            "query": query,
            "chunks_found": len(chunks),
            "retrieval_time": round(retrieval_time, 2),
            "chunks": chunks
        }
    
    except Exception as e:
        logger.error(f"Error in /search: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# Startup/Shutdown
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """On server startup"""
    logger.info("Finance RAG API starting up...")
    logger.info(f"Database: {config.DB_PATH}")
    logger.info(f"LLM Model: {config.LLM_MODEL}")
    
    # Check database exists
    db = get_db()
    if db:
        doc_count = get_document_count()
        chunk_count = get_chunk_count()
        embedded_count = get_embedded_count()
        logger.info(f"Database ready: {doc_count} docs, {chunk_count} chunks, {embedded_count} embedded")
        db.close()
    else:
        logger.warning("Database not found. Run data ingestion first.")

@app.on_event("shutdown")
async def shutdown_event():
    """On server shutdown"""
    logger.info("Finance RAG API shutting down...")

# ============================================================================
# Main
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        log_level="debug"
    )
