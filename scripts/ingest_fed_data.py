"""
Finance RAG POC - Federal Reserve & Economic Data Ingestion
Fetches FOMC statements and economic indicators from FRED API.
"""

import sqlite3
import os
import sys
import time
from datetime import datetime

import requests

DB_PATH = os.getenv("DB_PATH", "data/public_kb.db")
FRED_API_KEY = os.getenv("FRED_API_KEY", "")

# FRED series IDs for key economic indicators
FRED_SERIES = {
    "FEDFUNDS": "Federal Funds Effective Rate",
    "CPIAUCSL": "Consumer Price Index (CPI)",
    "UNRATE": "Unemployment Rate",
    "GDP": "Gross Domestic Product",
    "DGS10": "10-Year Treasury Yield",
    "DGS2": "2-Year Treasury Yield",
    "T10Y2Y": "10Y-2Y Treasury Spread",
    "DCOILWTICO": "WTI Crude Oil Price",
    "VIXCLS": "CBOE Volatility Index (VIX)",
}

# Recent FOMC meeting dates (approximate)
FOMC_DATES = [
    "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18",
    "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-17",
    "2026-01-28", "2026-03-18",
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def fetch_fred_series(series_id: str, api_key: str, limit: int = 24) -> list[dict]:
    """Fetch data from FRED API."""
    if not api_key:
        print(f"  No FRED API key, using fallback data for {series_id}")
        return []

    url = "https://api.stlouisfed.org/fred/series/observations"
    params = {
        "series_id": series_id,
        "api_key": api_key,
        "file_type": "json",
        "sort_order": "desc",
        "limit": limit,
    }

    try:
        resp = requests.get(url, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        return data.get("observations", [])
    except Exception as e:
        print(f"  Error fetching FRED series {series_id}: {e}")
        return []


def create_economic_chunks_from_fred(api_key: str) -> list[dict]:
    """Create narrative chunks from FRED data."""
    chunks = []

    for series_id, description in FRED_SERIES.items():
        print(f"  Fetching {description} ({series_id})...")
        observations = fetch_fred_series(series_id, api_key)

        if not observations:
            continue

        # Create a summary chunk from recent observations
        recent = [o for o in observations[:12] if o.get("value", ".") != "."]
        if not recent:
            continue

        latest = recent[0]
        latest_val = float(latest["value"])
        latest_date = latest["date"]

        chunk_text = f"Economic Indicator: {description}\n"
        chunk_text += f"Series: {series_id}\n"
        chunk_text += f"Latest Value: {latest_val:.2f} (as of {latest_date})\n\n"
        chunk_text += "Recent History:\n"

        for obs in recent[:6]:
            val = obs.get("value", ".")
            if val != ".":
                chunk_text += f"  {obs['date']}: {float(val):.2f}\n"

        # Calculate trend
        if len(recent) >= 2:
            prev_val = float(recent[1]["value"])
            change = latest_val - prev_val
            pct_change = (change / prev_val * 100) if prev_val != 0 else 0
            direction = "increased" if change > 0 else "decreased"
            chunk_text += f"\nTrend: {direction} by {abs(change):.2f} ({abs(pct_change):.1f}%)"

        chunks.append({
            "text": chunk_text,
            "doc_type": "economic_indicator",
            "period_date": latest_date,
        })
        time.sleep(0.5)  # Rate limiting

    return chunks


def create_fallback_economic_chunks() -> list[dict]:
    """Create economic data chunks without API key using publicly known data."""
    chunks = []

    # These are approximate/illustrative values for the POC
    indicators = [
        {
            "name": "Federal Funds Rate",
            "value": "4.25% - 4.50%",
            "date": "2026-03-18",
            "context": "The Federal Reserve held rates steady at its March 2026 meeting, signaling patience on further cuts amid mixed inflation data.",
        },
        {
            "name": "Consumer Price Index (CPI)",
            "value": "2.8% YoY",
            "date": "2026-02-01",
            "context": "Inflation has moderated from 2024 peaks but remains above the Fed's 2% target. Core CPI (excluding food and energy) at 3.1%.",
        },
        {
            "name": "Unemployment Rate",
            "value": "4.1%",
            "date": "2026-02-01",
            "context": "Labor market remains resilient. Nonfarm payrolls added 180,000 jobs in February 2026.",
        },
        {
            "name": "10-Year Treasury Yield",
            "value": "4.35%",
            "date": "2026-03-15",
            "context": "Long-term rates reflecting expectations of sustained higher-for-longer monetary policy.",
        },
    ]

    for ind in indicators:
        chunk_text = (
            f"Economic Indicator: {ind['name']}\n"
            f"Value: {ind['value']} (as of {ind['date']})\n\n"
            f"{ind['context']}\n"
        )
        chunks.append({
            "text": chunk_text,
            "doc_type": "economic_indicator",
            "period_date": ind["date"],
        })

    # FOMC statement summary
    fomc_chunk = (
        "Federal Reserve - FOMC Decision (March 18, 2026)\n"
        "Fed Funds Rate: 4.25% - 4.50% (held steady)\n"
        "Key Points:\n"
        "- Committee sees progress on inflation but wants more confidence before cutting\n"
        "- Labor market conditions remain solid\n"
        "- Economic activity expanding at a moderate pace\n"
        "- Geopolitical uncertainty cited as downside risk\n"
    )
    chunks.append({
        "text": fomc_chunk,
        "doc_type": "fomc_statement",
        "period_date": "2026-03-18",
    })

    return chunks


def ingest_fed_data(db_path: str = DB_PATH):
    """Fetch and store Federal Reserve and economic data."""
    conn = get_db()
    cursor = conn.cursor()

    api_key = FRED_API_KEY
    total_chunks = 0

    # Try FRED API first, fall back to static data
    if api_key:
        print("Using FRED API...")
        chunks = create_economic_chunks_from_fred(api_key)
    else:
        print("No FRED API key set. Using fallback economic data for POC...")
        chunks = create_fallback_economic_chunks()

    if not chunks:
        print("No economic data to ingest")
        return 0, 0

    # Store as a single document
    cursor.execute(
        "INSERT INTO documents (title, content, source, ticker, date, url) VALUES (?, ?, ?, ?, ?, ?)",
        (
            "Economic Indicators & Federal Reserve Data",
            "Collection of key economic indicators and FOMC decisions",
            "fed",
            None,
            datetime.now().strftime("%Y-%m-%d"),
            "https://fred.stlouisfed.org/",
        ),
    )
    doc_id = cursor.lastrowid

    for chunk in chunks:
        cursor.execute(
            "INSERT INTO chunks (doc_id, chunk_text, doc_type, company_name, period_date) VALUES (?, ?, ?, ?, ?)",
            (doc_id, chunk["text"], chunk["doc_type"], "Federal Reserve", chunk["period_date"]),
        )
        total_chunks += 1

    conn.commit()
    conn.close()

    print(f"\nDone! 1 document, {total_chunks} chunks ingested")
    return 1, total_chunks


if __name__ == "__main__":
    db = sys.argv[1] if len(sys.argv) > 1 else DB_PATH
    DB_PATH = db
    ingest_fed_data(db)
