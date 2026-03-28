"""
Finance RAG POC - Database Setup
Creates SQLite database with schema for documents and chunks.
"""

import sqlite3
import os
import sys

DB_PATH = os.getenv("DB_PATH", "data/public_kb.db")


def setup_database(db_path: str = DB_PATH):
    """Create the database and tables."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Documents table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            source TEXT NOT NULL CHECK(source IN ('wikipedia', 'sec', 'stock', 'fed', 'news')),
            ticker TEXT,
            date TEXT,
            url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Chunks table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doc_id INTEGER NOT NULL,
            chunk_text TEXT NOT NULL,
            embedding BLOB,
            doc_type TEXT,
            company_name TEXT,
            period_date TEXT,
            FOREIGN KEY (doc_id) REFERENCES documents(id) ON DELETE CASCADE
        )
    """)

    # Indexes for fast filtering
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_documents_source ON documents(source)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_documents_ticker ON documents(ticker)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_documents_date ON documents(date)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_chunks_doc_id ON chunks(doc_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_chunks_doc_type ON chunks(doc_type)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_chunks_company ON chunks(company_name)")

    conn.commit()

    # Verify
    tables = cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()
    table_names = [t[0] for t in tables]

    print(f"Database created at: {db_path}")
    print(f"Tables: {table_names}")

    for table in ["documents", "chunks"]:
        if table in table_names:
            cols = cursor.execute(f"PRAGMA table_info({table})").fetchall()
            print(f"\n{table} columns:")
            for col in cols:
                print(f"  {col[1]} ({col[2]})")

    conn.close()
    return True


if __name__ == "__main__":
    db = sys.argv[1] if len(sys.argv) > 1 else DB_PATH
    setup_database(db)
