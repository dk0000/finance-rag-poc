"""
Finance RAG POC - Hybrid Retrieval System
Implements cosine similarity vector search + BM25 keyword search.
"""

import sqlite3
import struct
import math
import re
import os
import time
from collections import Counter

import requests

DB_PATH = os.getenv("DB_PATH", "data/public_kb.db")
OLLAMA_ENDPOINT = os.getenv("OLLAMA_ENDPOINT", "http://localhost:11434/api")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_query_embedding(text: str) -> list[float] | None:
    """Get embedding vector for a query."""
    try:
        resp = requests.post(
            f"{OLLAMA_ENDPOINT}/embed",
            json={"model": EMBEDDING_MODEL, "input": text},
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        embeddings = data.get("embeddings", [])
        return embeddings[0] if embeddings else None
    except Exception as e:
        print(f"Query embedding error: {e}")
        return None


def unpack_embedding(blob: bytes) -> list[float]:
    """Unpack a float32 embedding from bytes."""
    n = len(blob) // 4
    return list(struct.unpack(f"{n}f", blob))


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Compute cosine similarity between two vectors."""
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def tokenize(text: str) -> list[str]:
    """Simple tokenizer for BM25."""
    return re.findall(r"\w+", text.lower())


def bm25_score(query_tokens: list[str], doc_tokens: list[str], avg_dl: float, n_docs: int, df: dict[str, int], k1: float = 1.5, b: float = 0.75) -> float:
    """Calculate BM25 score for a document."""
    doc_len = len(doc_tokens)
    doc_tf = Counter(doc_tokens)
    score = 0.0

    for token in query_tokens:
        if token not in doc_tf:
            continue
        tf = doc_tf[token]
        doc_freq = df.get(token, 0)
        idf = math.log((n_docs - doc_freq + 0.5) / (doc_freq + 0.5) + 1)
        tf_norm = (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * doc_len / avg_dl))
        score += idf * tf_norm

    return score


def search(
    query: str,
    k: int = 5,
    ticker_filter: list[str] | None = None,
    doc_type_filter: list[str] | None = None,
    date_range: dict | None = None,
    vector_weight: float = 0.7,
    bm25_weight: float = 0.3,
) -> list[dict]:
    """
    Hybrid search: vector similarity + BM25 keyword matching.

    Returns list of dicts with chunk_text, document info, and relevance_score.
    """
    conn = get_db()
    cursor = conn.cursor()

    # Build query with filters
    sql = """
        SELECT c.id, c.chunk_text, c.embedding, c.doc_type, c.company_name, c.period_date,
               d.title, d.ticker, d.date, d.source, d.url
        FROM chunks c
        JOIN documents d ON c.doc_id = d.id
        WHERE 1=1
    """
    params = []

    if ticker_filter:
        placeholders = ",".join("?" * len(ticker_filter))
        sql += f" AND d.ticker IN ({placeholders})"
        params.extend(ticker_filter)

    if doc_type_filter:
        placeholders = ",".join("?" * len(doc_type_filter))
        sql += f" AND c.doc_type IN ({placeholders})"
        params.extend(doc_type_filter)

    if date_range:
        if date_range.get("start"):
            sql += " AND d.date >= ?"
            params.append(date_range["start"])
        if date_range.get("end"):
            sql += " AND d.date <= ?"
            params.append(date_range["end"])

    rows = cursor.execute(sql, params).fetchall()
    conn.close()

    if not rows:
        return []

    # Get query embedding for vector search
    query_embedding = get_query_embedding(query)

    # Prepare BM25 data
    query_tokens = tokenize(query)
    all_doc_tokens = []
    for row in rows:
        all_doc_tokens.append(tokenize(row["chunk_text"]))

    avg_dl = sum(len(t) for t in all_doc_tokens) / len(all_doc_tokens) if all_doc_tokens else 1
    n_docs = len(rows)

    # Document frequency for BM25
    df: dict[str, int] = {}
    for tokens in all_doc_tokens:
        for token in set(tokens):
            df[token] = df.get(token, 0) + 1

    # Score each chunk
    scored = []
    for i, row in enumerate(rows):
        # Vector similarity score
        vec_score = 0.0
        if query_embedding and row["embedding"]:
            chunk_embedding = unpack_embedding(row["embedding"])
            vec_score = cosine_similarity(query_embedding, chunk_embedding)

        # BM25 score
        bm25 = bm25_score(query_tokens, all_doc_tokens[i], avg_dl, n_docs, df)

        # Normalize BM25 to 0-1 range (approximate)
        bm25_normalized = min(bm25 / 10.0, 1.0) if bm25 > 0 else 0.0

        # Combined score
        combined = vector_weight * vec_score + bm25_weight * bm25_normalized

        scored.append({
            "chunk_text": row["chunk_text"],
            "document": {
                "title": row["title"],
                "ticker": row["ticker"],
                "date": row["date"],
                "source": row["source"],
                "url": row["url"],
            },
            "relevance_score": round(combined, 4),
            "metadata": {
                "doc_type": row["doc_type"],
                "company_name": row["company_name"],
                "period_date": row["period_date"],
                "vector_score": round(vec_score, 4),
                "bm25_score": round(bm25_normalized, 4),
            },
        })

    # Sort by relevance and return top-k
    scored.sort(key=lambda x: x["relevance_score"], reverse=True)
    return scored[:k]
