"""
Finance RAG POC - SEC EDGAR Filing Ingestion
Fetches 10-K and 10-Q filings from SEC EDGAR for target companies.
"""

import sqlite3
import os
import sys
import time
import re

import requests

DB_PATH = os.getenv("DB_PATH", "data/public_kb.db")

# SEC requires a User-Agent header with contact info
SEC_HEADERS = {
    "User-Agent": "FinanceRAGPOC research@example.com",
    "Accept-Encoding": "gzip, deflate",
}

# Company CIK numbers (Central Index Key) for SEC EDGAR - Top 20
COMPANIES = {
    "AAPL": {"cik": "0000320193", "name": "Apple Inc."},
    "MSFT": {"cik": "0000789019", "name": "Microsoft Corporation"},
    "TSLA": {"cik": "0001318605", "name": "Tesla Inc."},
    "GOOGL": {"cik": "0001652044", "name": "Alphabet Inc."},
    "AMZN": {"cik": "0001018724", "name": "Amazon.com Inc."},
    "NVDA": {"cik": "0001045810", "name": "NVIDIA Corporation"},
    "META": {"cik": "0001326801", "name": "Meta Platforms Inc."},
    "JPM": {"cik": "0000019617", "name": "JPMorgan Chase & Co."},
    "BAC": {"cik": "0000070858", "name": "Bank of America Corp."},
    "GS": {"cik": "0000886982", "name": "Goldman Sachs Group Inc."},
    "WFC": {"cik": "0000072971", "name": "Wells Fargo & Co."},
    "WMT": {"cik": "0000104169", "name": "Walmart Inc."},
    "KO": {"cik": "0000021344", "name": "The Coca-Cola Company"},
    "PG": {"cik": "0000080424", "name": "Procter & Gamble Co."},
    "MCD": {"cik": "0000063908", "name": "McDonald's Corporation"},
    "HD": {"cik": "0000354950", "name": "The Home Depot Inc."},
    "V": {"cik": "0001403161", "name": "Visa Inc."},
    "UNH": {"cik": "0000731766", "name": "UnitedHealth Group Inc."},
    "JNJ": {"cik": "0000200406", "name": "Johnson & Johnson"},
    "XOM": {"cik": "0000034088", "name": "Exxon Mobil Corporation"},
}

# Key sections to extract from filings
SECTION_PATTERNS = [
    (r"(?i)(item\s*1a[\.\s]*risk\s*factors)", "Risk Factors"),
    (r"(?i)(item\s*7[\.\s]*management.s\s*discussion)", "MD&A"),
    (r"(?i)(item\s*8[\.\s]*financial\s*statements)", "Financial Statements"),
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def fetch_filings_list(cik: str, filing_type: str = "10-K", count: int = 5) -> list[dict]:
    """Fetch list of filings from SEC EDGAR API."""
    url = f"https://efts.sec.gov/LATEST/search-index?q=%22{filing_type}%22&dateRange=custom&startdt=2022-01-01&enddt=2025-12-31&forms={filing_type}&entities={cik}"

    # Use the EDGAR full-text search API
    submissions_url = f"https://data.sec.gov/submissions/CIK{cik}.json"

    try:
        resp = requests.get(submissions_url, headers=SEC_HEADERS, timeout=30)
        resp.raise_for_status()
        data = resp.json()

        recent = data.get("filings", {}).get("recent", {})
        forms = recent.get("form", [])
        dates = recent.get("filingDate", [])
        accessions = recent.get("accessionNumber", [])
        primary_docs = recent.get("primaryDocument", [])

        filings = []
        for i, form in enumerate(forms):
            if form == filing_type and len(filings) < count:
                accession_clean = accessions[i].replace("-", "")
                filings.append({
                    "form": form,
                    "date": dates[i],
                    "accession": accessions[i],
                    "url": f"https://www.sec.gov/Archives/edgar/data/{cik.lstrip('0')}/{accession_clean}/{primary_docs[i]}",
                })

        return filings

    except Exception as e:
        print(f"  Error fetching filing list: {e}")
        return []


def fetch_filing_text(url: str) -> str:
    """Fetch the text content of a filing."""
    try:
        resp = requests.get(url, headers=SEC_HEADERS, timeout=60)
        resp.raise_for_status()
        text = resp.text

        # Strip HTML tags for a rough text extraction
        text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.DOTALL)
        text = re.sub(r"<script[^>]*>.*?</script>", "", text, flags=re.DOTALL)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"&nbsp;", " ", text)
        text = re.sub(r"&amp;", "&", text)
        text = re.sub(r"&lt;", "<", text)
        text = re.sub(r"&gt;", ">", text)
        text = re.sub(r"\s+", " ", text).strip()

        return text

    except Exception as e:
        print(f"  Error fetching filing text: {e}")
        return ""


def extract_sections(text: str) -> dict[str, str]:
    """Extract key sections from filing text."""
    sections = {}

    for pattern, section_name in SECTION_PATTERNS:
        match = re.search(pattern, text)
        if match:
            start = match.start()
            # Take up to 5000 chars from section start
            section_text = text[start : start + 5000]
            sections[section_name] = section_text.strip()

    # If no sections found, take first 3000 chars as summary
    if not sections:
        sections["Summary"] = text[:3000].strip()

    return sections


def ingest_sec_filings(db_path: str = DB_PATH):
    """Fetch and store SEC filings for all target companies."""
    conn = get_db()
    cursor = conn.cursor()

    total_docs = 0
    total_chunks = 0

    for ticker, info in COMPANIES.items():
        cik = info["cik"]
        company = info["name"]

        for filing_type in ["10-K", "10-Q"]:
            print(f"\nFetching {ticker} {filing_type} filings...")
            filings = fetch_filings_list(cik, filing_type, count=3)

            if not filings:
                print(f"  No {filing_type} filings found for {ticker}")
                continue

            for filing in filings:
                print(f"  Processing {filing['form']} filed {filing['date']}...")

                # Rate limit: 1 request per second per SEC guidelines
                time.sleep(1)

                text = fetch_filing_text(filing["url"])
                if not text:
                    print(f"  Failed to fetch filing text, skipping")
                    continue

                # Store document
                cursor.execute(
                    "INSERT INTO documents (title, content, source, ticker, date, url) VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        f"{company} ({ticker}) - {filing['form']} ({filing['date']})",
                        text[:10000],  # Store first 10k chars as content
                        "sec",
                        ticker,
                        filing["date"],
                        filing["url"],
                    ),
                )
                doc_id = cursor.lastrowid
                total_docs += 1

                # Extract and store section chunks
                sections = extract_sections(text)
                for section_name, section_text in sections.items():
                    # Split long sections into ~500 word chunks
                    words = section_text.split()
                    for i in range(0, len(words), 400):
                        chunk = " ".join(words[i : i + 500])
                        header = f"{company} ({ticker}) {filing['form']} {filing['date']} | {section_name}"
                        chunk_with_header = f"{header}\n\n{chunk}"

                        cursor.execute(
                            "INSERT INTO chunks (doc_id, chunk_text, doc_type, company_name, period_date) VALUES (?, ?, ?, ?, ?)",
                            (doc_id, chunk_with_header, filing["form"], company, filing["date"]),
                        )
                        total_chunks += 1

                print(f"  Stored: {len(sections)} sections, chunks so far: {total_chunks}")

                # Rate limiting between filings
                time.sleep(1)

    conn.commit()
    conn.close()

    print(f"\nDone! Total: {total_docs} documents, {total_chunks} chunks")
    return total_docs, total_chunks


if __name__ == "__main__":
    db = sys.argv[1] if len(sys.argv) > 1 else DB_PATH
    DB_PATH = db
    ingest_sec_filings(db)
