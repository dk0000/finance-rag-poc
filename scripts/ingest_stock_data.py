"""
Finance RAG POC - Stock Market Data Ingestion
Fetches historical stock data using yfinance and creates narrative chunks.
"""

import sqlite3
import os
import sys
from datetime import datetime, timedelta

import yfinance as yf
import pandas as pd

DB_PATH = os.getenv("DB_PATH", "data/public_kb.db")

COMPANIES = {
    # Large Cap Tech
    "AAPL": "Apple Inc.",
    "MSFT": "Microsoft Corporation",
    "GOOGL": "Alphabet Inc.",
    "AMZN": "Amazon.com Inc.",
    "NVDA": "NVIDIA Corporation",
    "META": "Meta Platforms Inc.",
    "TSLA": "Tesla Inc.",
    # Finance
    "JPM": "JPMorgan Chase & Co.",
    "BAC": "Bank of America Corp.",
    "GS": "Goldman Sachs Group Inc.",
    "WFC": "Wells Fargo & Co.",
    # Consumer
    "WMT": "Walmart Inc.",
    "KO": "The Coca-Cola Company",
    "PG": "Procter & Gamble Co.",
    "MCD": "McDonald's Corporation",
    "HD": "The Home Depot Inc.",
}


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def create_monthly_chunk(ticker: str, company: str, monthly_data: pd.DataFrame, month_label: str) -> str:
    """Create a narrative chunk summarizing one month of stock data."""
    if monthly_data.empty:
        return ""

    open_price = monthly_data["Open"].iloc[0]
    close_price = monthly_data["Close"].iloc[-1]
    high = monthly_data["High"].max()
    low = monthly_data["Low"].min()
    volume = monthly_data["Volume"].sum()
    avg_volume = monthly_data["Volume"].mean()
    pct_change = ((close_price - open_price) / open_price) * 100

    direction = "up" if pct_change > 0 else "down"
    chunk = (
        f"{company} ({ticker}) - {month_label}\n"
        f"Price Range: ${low:.2f} - ${high:.2f}\n"
        f"Opening Price: ${open_price:.2f} | Closing Price: ${close_price:.2f} ({pct_change:+.1f}% {direction})\n"
        f"Trading Volume: {volume/1e6:.1f}M shares | Daily Avg: {avg_volume/1e6:.1f}M\n"
    )
    return chunk


def ingest_stock_data(db_path: str = DB_PATH):
    """Fetch and store stock data for all companies."""
    conn = get_db()
    cursor = conn.cursor()

    end_date = datetime.now()
    start_date = end_date - timedelta(days=730)  # ~2 years

    total_docs = 0
    total_chunks = 0

    for ticker, company in COMPANIES.items():
        print(f"\nFetching {ticker} ({company})...")
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(start=start_date.strftime("%Y-%m-%d"), end=end_date.strftime("%Y-%m-%d"))

            if hist.empty:
                print(f"  No data for {ticker}, skipping")
                continue

            # Get additional info
            info = stock.info
            market_cap = info.get("marketCap", 0)
            pe_ratio = info.get("trailingPE", None)
            fifty_two_week_high = info.get("fiftyTwoWeekHigh", None)
            fifty_two_week_low = info.get("fiftyTwoWeekLow", None)
            sector = info.get("sector", "Unknown")

            # Company overview chunk
            overview = (
                f"{company} ({ticker}) - Company Overview\n"
                f"Sector: {sector}\n"
                f"Market Cap: ${market_cap/1e9:.1f}B\n"
            )
            if pe_ratio:
                overview += f"P/E Ratio: {pe_ratio:.1f}x\n"
            if fifty_two_week_high and fifty_two_week_low:
                overview += f"52-Week Range: ${fifty_two_week_low:.2f} - ${fifty_two_week_high:.2f}\n"

            # Store as document
            cursor.execute(
                "INSERT INTO documents (title, content, source, ticker, date, url) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    f"{company} ({ticker}) - Stock Data",
                    overview,
                    "stock",
                    ticker,
                    end_date.strftime("%Y-%m-%d"),
                    f"https://finance.yahoo.com/quote/{ticker}",
                ),
            )
            doc_id = cursor.lastrowid
            total_docs += 1

            # Store overview chunk
            cursor.execute(
                "INSERT INTO chunks (doc_id, chunk_text, doc_type, company_name, period_date) VALUES (?, ?, ?, ?, ?)",
                (doc_id, overview, "stock_overview", company, end_date.strftime("%Y-%m-%d")),
            )
            total_chunks += 1

            # Create monthly chunks
            hist.index = pd.to_datetime(hist.index)
            if hist.index.tz is not None:
                hist.index = hist.index.tz_localize(None)

            for period, monthly_data in hist.groupby(hist.index.to_period("M")):
                month_label = period.strftime("%B %Y")
                chunk_text = create_monthly_chunk(ticker, company, monthly_data, month_label)
                if chunk_text:
                    cursor.execute(
                        "INSERT INTO chunks (doc_id, chunk_text, doc_type, company_name, period_date) VALUES (?, ?, ?, ?, ?)",
                        (doc_id, chunk_text, "stock_monthly", company, str(period)),
                    )
                    total_chunks += 1

            print(f"  Stored {ticker}: 1 doc, {total_chunks} chunks so far")

        except Exception as e:
            print(f"  Error fetching {ticker}: {e}")
            continue

    conn.commit()
    conn.close()

    print(f"\nDone! Total: {total_docs} documents, {total_chunks} chunks")
    return total_docs, total_chunks


if __name__ == "__main__":
    db = sys.argv[1] if len(sys.argv) > 1 else DB_PATH
    DB_PATH = db
    ingest_stock_data(db)
