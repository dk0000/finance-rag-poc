"""
Finance RAG POC - Embedding Script
Embeds all chunks using Ollama's nomic-embed-text model.
"""

import sqlite3
import os
import sys
import struct
import time

import requests

DB_PATH = os.getenv("DB_PATH", "data/public_kb.db")
OLLAMA_ENDPOINT = os.getenv("OLLAMA_ENDPOINT", "http://localhost:11434/api")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_embedding(text: str) -> bytes | None:
    """Get embedding from Ollama."""
    try:
        resp = requests.post(
            f"{OLLAMA_ENDPOINT}/embed",
            json={"model": EMBEDDING_MODEL, "input": text},
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        embeddings = data.get("embeddings", [])
        if not embeddings:
            return None
        # Pack as float32 array
        return struct.pack(f"{len(embeddings[0])}f", *embeddings[0])
    except Exception as e:
        print(f"  Embedding error: {e}")
        return None


def embed_all(db_path: str = DB_PATH):
    """Embed all un-embedded chunks."""
    conn = get_db()
    cursor = conn.cursor()

    # Get chunks without embeddings
    rows = cursor.execute(
        "SELECT id, chunk_text FROM chunks WHERE embedding IS NULL"
    ).fetchall()

    total = len(rows)
    if total == 0:
        print("All chunks already embedded!")
        return 0

    print(f"Embedding {total} chunks with {EMBEDDING_MODEL}...")

    embedded = 0
    failed = 0
    start = time.time()

    for i, row in enumerate(rows):
        chunk_id = row["id"]
        text = row["chunk_text"]

        embedding = get_embedding(text)
        if embedding:
            cursor.execute(
                "UPDATE chunks SET embedding = ? WHERE id = ?",
                (embedding, chunk_id),
            )
            embedded += 1
        else:
            failed += 1

        if (i + 1) % 50 == 0 or (i + 1) == total:
            elapsed = time.time() - start
            rate = (i + 1) / elapsed if elapsed > 0 else 0
            print(f"  Progress: {i + 1}/{total} ({rate:.0f}/sec) | Embedded: {embedded} | Failed: {failed}")
            conn.commit()

    conn.commit()
    conn.close()

    elapsed = time.time() - start
    print(f"\nDone! {embedded}/{total} chunks embedded in {elapsed:.1f}s ({failed} failed)")
    return embedded


if __name__ == "__main__":
    db = sys.argv[1] if len(sys.argv) > 1 else DB_PATH
    DB_PATH = db
    embed_all(db)
