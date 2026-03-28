"""
Finance RAG POC - Financial News Ingestion
Fetches financial news articles. Uses NewsAPI if available, otherwise creates
sample financial news chunks for the POC.
"""

import sqlite3
import os
import sys
import re
from datetime import datetime

import requests

DB_PATH = os.getenv("DB_PATH", "data/public_kb.db")
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")

FINANCE_KEYWORDS = [
    "earnings", "revenue", "profit", "stock", "market", "IPO",
    "fed", "inflation", "rates", "economy", "recession",
    "acquisition", "merger", "bankruptcy", "dividend",
]

TICKER_PATTERN = re.compile(r"\b([A-Z]{2,5})\b")

KNOWN_TICKERS = {
    "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA",
    "JPM", "BAC", "GS", "WFC", "WMT", "KO", "PG", "MCD", "HD",
}


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def extract_tickers(text: str) -> list[str]:
    """Extract known stock tickers from text."""
    found = set(TICKER_PATTERN.findall(text))
    return sorted(found & KNOWN_TICKERS)


def fetch_news_api(api_key: str) -> list[dict]:
    """Fetch financial news from NewsAPI."""
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": "stock market OR earnings OR federal reserve",
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 50,
        "apiKey": api_key,
    }

    try:
        resp = requests.get(url, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        return data.get("articles", [])
    except Exception as e:
        print(f"  Error fetching news: {e}")
        return []


def create_fallback_news() -> list[dict]:
    """Create sample financial news chunks for POC without API key."""
    return [
        {
            "title": "Tech Earnings Season Wraps Up With Strong Results",
            "content": (
                "Major technology companies reported strong Q4 2025 earnings. "
                "Apple revenue grew 5% YoY driven by iPhone and Services. "
                "Microsoft cloud revenue surged 22% with Azure growth accelerating. "
                "NVIDIA continued to dominate AI chip market with record datacenter revenue."
            ),
            "date": "2026-02-15",
            "source_name": "Financial Times",
            "tickers": ["AAPL", "MSFT", "NVDA"],
        },
        {
            "title": "Federal Reserve Signals Cautious Approach to Rate Cuts",
            "content": (
                "The Federal Reserve held interest rates steady at 4.25-4.50% at its January meeting. "
                "Chair indicated the committee wants to see more progress on inflation before cutting. "
                "Markets now pricing in fewer rate cuts for 2026 compared to earlier expectations. "
                "Treasury yields rose following the announcement."
            ),
            "date": "2026-01-30",
            "source_name": "Reuters",
            "tickers": [],
        },
        {
            "title": "Tesla Deliveries Beat Expectations in Q4",
            "content": (
                "Tesla reported Q4 2025 deliveries of 510,000 vehicles, beating analyst estimates. "
                "Full year deliveries reached 1.95 million, up 12% YoY. "
                "Model Y remained the best-selling vehicle globally. "
                "Stock rose 8% in after-hours trading on the news."
            ),
            "date": "2026-01-05",
            "source_name": "CNBC",
            "tickers": ["TSLA"],
        },
        {
            "title": "Banking Sector Reports Record Q4 Profits",
            "content": (
                "JPMorgan Chase reported Q4 net income of $13.2B, beating estimates. "
                "Investment banking fees surged 46% as deal-making activity recovered. "
                "Goldman Sachs also posted strong results with trading revenue up 25%. "
                "Bank of America saw steady growth in consumer lending."
            ),
            "date": "2026-01-17",
            "source_name": "Bloomberg",
            "tickers": ["JPM", "GS", "BAC"],
        },
        {
            "title": "Walmart Raises Full-Year Guidance on Strong Holiday Sales",
            "content": (
                "Walmart raised its fiscal 2026 earnings guidance after strong holiday quarter. "
                "Same-store sales grew 4.2% driven by grocery and e-commerce. "
                "E-commerce sales increased 22% YoY as delivery capabilities expanded. "
                "The company announced plans to open 150 new stores over next two years."
            ),
            "date": "2026-02-20",
            "source_name": "Wall Street Journal",
            "tickers": ["WMT"],
        },
        {
            "title": "AI Spending Drives Cloud Revenue Growth Across Big Tech",
            "content": (
                "Cloud computing revenue accelerated across major providers in Q4 2025. "
                "Amazon AWS grew 19% to $24.2B as enterprises adopted AI workloads. "
                "Microsoft Azure grew 22% with AI services becoming a key differentiator. "
                "Google Cloud reached $11.4B in quarterly revenue, up 26% YoY."
            ),
            "date": "2026-02-10",
            "source_name": "TechCrunch",
            "tickers": ["AMZN", "MSFT", "GOOGL"],
        },
        {
            "title": "Consumer Spending Remains Resilient Despite Inflation Concerns",
            "content": (
                "Retail sales data showed consumer spending remained solid in January 2026. "
                "Consumer staples companies like Procter & Gamble and Coca-Cola reported stable demand. "
                "McDonald's saw 3.5% same-store sales growth globally. "
                "Home Depot benefited from housing renovation trends despite higher mortgage rates."
            ),
            "date": "2026-02-25",
            "source_name": "MarketWatch",
            "tickers": ["PG", "KO", "MCD", "HD"],
        },
        {
            "title": "NVIDIA Unveils Next-Gen AI Chips at GTC Conference",
            "content": (
                "NVIDIA announced its next-generation Blackwell Ultra GPU architecture at GTC 2026. "
                "New chips promise 4x performance improvement for AI training workloads. "
                "Major cloud providers committed to early adoption. "
                "Stock hit all-time high following the announcement, pushing market cap above $4T."
            ),
            "date": "2026-03-20",
            "source_name": "The Verge",
            "tickers": ["NVDA"],
        },
        {
            "title": "Oil Prices Rise on Supply Concerns",
            "content": (
                "WTI crude oil prices rose to $78/barrel amid Middle East supply disruptions. "
                "Energy sector stocks rallied with the S&P 500 Energy index up 3% for the week. "
                "Higher oil prices add to inflation concerns and could complicate Fed rate decisions. "
                "Analysts expect oil to remain in $70-85 range through mid-2026."
            ),
            "date": "2026-03-10",
            "source_name": "Reuters",
            "tickers": [],
        },
        {
            "title": "Meta Platforms Reports Strong Ad Revenue Growth",
            "content": (
                "Meta Platforms reported Q4 2025 revenue of $45.8B, up 18% YoY. "
                "AI-driven ad targeting improvements drove higher engagement and ad pricing. "
                "Reality Labs losses narrowed to $3.8B for the quarter. "
                "Company announced $50B share buyback program, largest in tech history."
            ),
            "date": "2026-02-05",
            "source_name": "Financial Times",
            "tickers": ["META"],
        },
    ]


def ingest_financial_news(db_path: str = DB_PATH):
    """Fetch and store financial news articles."""
    conn = get_db()
    cursor = conn.cursor()

    total_docs = 0
    total_chunks = 0

    if NEWS_API_KEY:
        print("Using NewsAPI...")
        articles = fetch_news_api(NEWS_API_KEY)
        news_items = []
        for article in articles:
            tickers = extract_tickers(f"{article.get('title', '')} {article.get('description', '')}")
            news_items.append({
                "title": article.get("title", "Untitled"),
                "content": article.get("description", "") or article.get("content", ""),
                "date": article.get("publishedAt", "")[:10],
                "source_name": article.get("source", {}).get("name", "Unknown"),
                "tickers": tickers,
            })
    else:
        print("No NewsAPI key set. Using sample financial news for POC...")
        news_items = create_fallback_news()

    for item in news_items:
        if not item.get("content"):
            continue

        ticker_str = ", ".join(item["tickers"]) if item["tickers"] else None

        cursor.execute(
            "INSERT INTO documents (title, content, source, ticker, date, url) VALUES (?, ?, ?, ?, ?, ?)",
            (
                item["title"],
                item["content"],
                "news",
                ticker_str,
                item["date"],
                None,
            ),
        )
        doc_id = cursor.lastrowid
        total_docs += 1

        # Create chunk with header
        chunk_text = (
            f"{item['title']} - {item['date']}\n"
            f"Source: {item['source_name']}\n"
        )
        if item["tickers"]:
            chunk_text += f"Tickers: {', '.join(item['tickers'])}\n"
        chunk_text += f"\n{item['content']}"

        cursor.execute(
            "INSERT INTO chunks (doc_id, chunk_text, doc_type, company_name, period_date) VALUES (?, ?, ?, ?, ?)",
            (
                doc_id,
                chunk_text,
                "news",
                ", ".join(item["tickers"]) if item["tickers"] else "Market",
                item["date"],
            ),
        )
        total_chunks += 1

    conn.commit()
    conn.close()

    print(f"\nDone! {total_docs} documents, {total_chunks} chunks ingested")
    return total_docs, total_chunks


if __name__ == "__main__":
    db = sys.argv[1] if len(sys.argv) > 1 else DB_PATH
    DB_PATH = db
    ingest_financial_news(db)
