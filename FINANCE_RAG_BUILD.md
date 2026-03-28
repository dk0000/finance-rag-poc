# Finance RAG POC - Build Document v1.0

## Overview
Build a **Financial Knowledge RAG System** that lets users ask questions about:
- Public companies (SEC filings, 10-K/10-Q)
- Stock market data (historical prices, fundamentals)
- Financial news (CNBC, Reuters, Bloomberg abstracts)
- Economic indicators (Fed data, interest rates)

**Users can ask:**
- "What's Apple's revenue trend?" → Retrieved from SEC 10-K
- "How did Tesla stock perform in Q4?" → From stock data + earnings calls
- "What's the Fed doing about inflation?" → From Federal Reserve statements
- "Compare Tesla vs Ford on profitability" → Cross-company analysis

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   React Frontend (Vercel)                    │
│         Chat UI + Finance Dashboard + Source Links          │
└────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│            FastAPI Backend (Local / Railway)                │
│  Orchestrate retrieval, call LLM, manage conversation       │
└────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────┬──────────────────┬──────────────────┐
│   SQLite Vector  │   Ollama Local   │  Claude API      │
│   Database       │   Embeddings +   │  (for answer     │
│   (public_kb.db) │   LLM (Mistral)  │   generation)    │
└──────────────────┴──────────────────┴──────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                   Data Ingestion Pipeline                    │
│  SEC EDGAR API │ Yahoo Finance API │ Fed Data │ News APIs   │
└─────────────────────────────────────────────────────────────┘
```

---

## Phase 1: Project Setup

### Task 1.1: Initialize repo structure
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Git repo initialized with .gitignore
- ✅ Directory structure created (backend/, frontend/, data/, scripts/)
- ✅ README.md with quickstart instructions
- ✅ requirements.txt with Python deps
- ✅ package.json for frontend

**Implementation:**
```
finance-rag-poc/
├── README.md
├── .gitignore
├── requirements.txt
├── backend/
│   ├── app.py                 # FastAPI main server
│   ├── retrieval.py           # Vector search logic
│   ├── config.py              # Environment config
│   └── utils.py               # Helper functions
├── scripts/
│   ├── ingest_sec_filings.py  # SEC 10-K/10-Q scraper
│   ├── ingest_stock_data.py   # Yahoo Finance scraper
│   ├── ingest_fed_data.py     # Federal Reserve data
│   ├── chunk_finance_data.py  # Finance-specific chunking
│   └── embed_all.py           # Embedding orchestrator
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── components/
│   │       ├── ChatWidget.jsx
│   │       ├── SourcePanel.jsx
│   │       └── FinancialCard.jsx
│   └── package.json
├── data/
│   └── public_kb.db           # SQLite with vectors
└── docs/
    ├── FINANCE_DOMAIN.md      # Domain-specific chunking guide
    └── DATA_SOURCES.md        # API credentials & setup
```

**Action:** Create all directories and stub files.

---

## Phase 2: Data Ingestion (Finance)

### Task 2.1: Set up SQLite with vector support
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ SQLite db created with proper schema
- ✅ Tables: documents, chunks, metadata
- ✅ Columns: id, title, content, source, ticker, date, embedding, url
- ✅ Indexed on source & ticker for fast filtering
- ✅ DB file at `data/public_kb.db`

**Details:**
```python
# Key schema requirements:
# - documents: store raw SEC filings, news articles, economic data
# - chunks: 300-600 token chunks with finance-specific metadata
# - ticker, date, doc_type (10-K, 10-Q, earnings_call, news) indexed
# - Support for complex queries: "Apple 10-K filings from 2023"
```

### Task 2.2: Ingest SEC EDGAR filings
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Scrapes 10-K & 10-Q filings for top 20 public companies
- ✅ Stores: ticker, filing_date, accession_number, full_text
- ✅ Focuses on "Business", "Risk Factors", "Financial Performance" sections
- ✅ At least 50 filings ingested
- ✅ Handles rate limiting (SEC requires delays)

**Data Strategy:**
- Target companies: AAPL, MSFT, TSLA, GOOGL, AMZN, JPM, GS, BAC, WMT, KO
- Each 10-K is 50-100KB of text
- Extract key sections: MD&A (Management Discussion & Analysis), Risk Factors, Financial Statements

**Implementation Notes:**
```python
# Use SEC EDGAR API (free, no auth):
# https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000789019&type=10-K&dateb=&owner=exclude&count=100

# Parse HTML/text forms:
# - 10-K: Full annual report
# - 10-Q: Quarterly report (easier, smaller)
# Start with 10-K for 5 companies, then expand

# Finance-specific chunking:
# Don't split financial statements mid-table
# Keep related MD&A sections together
```

### Task 2.3: Ingest stock market data & fundamentals
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Fetches historical stock data (last 2 years) for 20 companies
- ✅ Includes: ticker, date, open, high, low, close, volume
- ✅ Calculates metrics: 52-week high/low, YTD return, volatility
- ✅ Stores as narrative chunks (not raw CSV)
- ✅ At least 100+ data chunks

**Data Format Example:**
```
Chunk:
"Apple Inc. (AAPL) Stock Performance
Period: Q4 2024 (Oct-Dec)
Price Range: $238.50 - $251.73
Trading Volume: 2.8B shares
YTD Return: +12.4%
52-Week High: $251.73 | Low: $157.41
Key Metrics:
- Average Daily Volume: 52.3M
- Volatility (30-day): 18.2%
- Price-to-Earnings: 28.5x"
```

**Implementation Notes:**
```python
# Use yfinance (free, simple):
# import yfinance as yf
# data = yf.download("AAPL", start="2023-01-01", end="2025-01-01")

# Convert time series to narrative chunks:
# - Weekly summaries with trend direction
# - Monthly performance vs S&P 500
# - Earnings announcement context
```

### Task 2.4: Ingest Federal Reserve & economic data
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Fetches Fed Funds Rate, Inflation (CPI), Unemployment from public APIs
- ✅ Recent FOMC statements (last 12 months)
- ✅ Treasury yield curve data
- ✅ Economic calendar events (expected vs actual)
- ✅ At least 50 economic data chunks

**Data Sources:**
- FRED API (free, Federal Reserve Economic Data): https://fred.stlouisfed.org/docs/api/
- ECB, BLS (Bureau of Labor Statistics)
- Treasury.gov yield data

**Chunk Format Example:**
```
"Federal Reserve - Monetary Policy Update (Jan 2025)
Fed Funds Rate: 4.25% - 4.50%
Inflation (PCE): 2.4% YoY
Unemployment Rate: 3.9%
Recent Decision: Held rates steady
Market Expectation: 2-3 cuts in 2025
Key Concerns:
- Sticky inflation in services sector
- Labor market cooling moderating
FOMC Next Meeting: March 18-19, 2025"
```

### Task 2.5: Ingest financial news
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Fetches recent news from 3 sources (NewsAPI, Financial Times, Reuters)
- ✅ Filters for finance-relevant articles only
- ✅ Stores: headline, summary, source, publish_date, ticker mentions
- ✅ At least 100 news chunks (last 30 days)
- ✅ Deduplicates near-identical articles

**Implementation Notes:**
```python
# Use NewsAPI free tier (100 requests/day):
# https://newsapi.org/docs/endpoints/everything

# Keywords for filtering:
# 'earnings', 'stock', 'market', 'economy', 'fed', 'inflation', 'rates'

# Extract ticker mentions from article text using regex
# Store as: news_date, ticker_mentions, sentiment_keyword
```

### Task 2.6: Finance-aware chunking strategy
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Chunks preserve financial tables (don't split Balance Sheet mid-row)
- ✅ Chunks include context (company name, filing date, metric type)
- ✅ Metadata: doc_type, ticker, period, metric_name, unit ($ millions, %)
- ✅ Token counts: 350-600 tokens per chunk (appropriate for financial language)
- ✅ Deduplicated across data sources (same metric in multiple docs)

**Finance Chunking Rules:**
```python
# Rule 1: Tables stay intact
# "Revenue Table 2023 vs 2022: Q1 $30B vs $28B..." as ONE chunk

# Rule 2: Context headers are required
# Include: "Apple Inc. 10-K 2024 | Revenue Analysis"

# Rule 3: Ratio & metric chunks are self-contained
# "Apple Gross Margin: 46.2% (up from 45.1% prior year)"
# Include: why it matters, comparison context

# Rule 4: Risk/MD&A sections stay cohesive
# Don't split "supply chain risk + mitigation" across chunks

# Implementation: Custom tokenizer for finance domain
```

---

## Phase 3: Embedding & Vector Search

### Task 3.1: Embed all chunks with Ollama
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Embeddings generated for all chunks (local Ollama)
- ✅ Model: nomic-embed-text (384-dim, finance-friendly)
- ✅ Embeddings stored in SQLite as BLOB
- ✅ Progress tracking (log every 50 embeddings)
- ✅ Deduplication: don't re-embed existing chunks
- ✅ Error handling: skip failed chunks, log them

**Performance Target:**
- ~100 embeddings/min on laptop
- Total time for 2000 chunks: ~20 mins

### Task 3.2: Implement vector search
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Query embedding + cosine similarity search in SQLite
- ✅ Top-k retrieval (default k=5)
- ✅ Metadata filtering: filter by ticker, doc_type, date range
- ✅ Hybrid search: combine vector similarity + keyword matching
- ✅ Returns: chunk text + document metadata + relevance score
- ✅ Fast: <500ms for typical query

**Hybrid Search Logic:**
```python
# BM25 keyword match (for financial terms like "earnings", "revenue")
# + Vector similarity
# Combine scores: 0.7 * vector_sim + 0.3 * keyword_score

# Allow filters:
# search("Apple profitability", ticker="AAPL", doc_type="10-K", year=2024)
```

---

## Phase 4: Backend API

### Task 4.1: Set up FastAPI server
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ FastAPI app with health check endpoint
- ✅ CORS configured for localhost:3000
- ✅ Environment variables loaded (API keys, paths)
- ✅ Error handling with proper HTTP status codes
- ✅ Logging configured (DEBUG level locally)
- ✅ Ready to accept POST /ask requests

**Key Endpoints:**
```
POST /ask - Main RAG chat endpoint
GET /status - System status (DB ready, embeddings, etc.)
GET /search - Raw vector search (for debugging)
POST /compare - Compare 2+ companies (advanced)
```

### Task 4.2: Implement RAG retrieval endpoint
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ POST /ask accepts query + optional filters
- ✅ Retrieves top-5 similar chunks via hybrid search
- ✅ Returns sources with: title, ticker, date, url (if available)
- ✅ Handles edge cases: empty results, embedding failures
- ✅ Latency: retrieval <500ms

**Input/Output:**
```json
// POST /ask
{
  "query": "What's Tesla's profitability trend?",
  "ticker_filter": "TSLA",
  "doc_type_filter": "10-K",
  "date_range": {"start": "2023-01-01", "end": "2025-01-01"}
}

// Response
{
  "chunks": [
    {
      "text": "...",
      "document": {"title": "...", "ticker": "TSLA", "date": "..."},
      "relevance_score": 0.87
    }
  ],
  "retrieval_time": 0.32
}
```

### Task 4.3: Implement LLM generation endpoint
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Takes query + retrieved chunks
- ✅ Generates finance-grounded answer via LLM
- ✅ Supports 2 backends: Ollama (local, free) OR Claude API (better quality)
- ✅ Includes reasoning: why these chunks were selected
- ✅ Temperature & top-p tuned for finance accuracy
- ✅ Latency: <5s for typical query

**Prompt Structure:**
```python
system = """You are a financial analyst. Answer questions about companies, 
markets, and economics using ONLY the provided context.

RULES:
1. Ground ALL statements in retrieved data
2. Cite specific numbers with their source (e.g., "Apple 10-K 2024")
3. If data is missing, say "I don't have that information"
4. Compare metrics across periods if asked (e.g., YoY growth)
5. Highlight anomalies or trends
6. For stock questions, include both fundamentals AND technicals if available
"""

user_prompt = f"""
Context from financial documents:
{retrieved_chunks}

Question: {user_query}

Provide a concise answer grounded in the context. 
If comparing companies, use consistent metrics.
"""
```

### Task 4.4: Multi-turn conversation support
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Conversation history stored in memory (dict with conv_id)
- ✅ Follow-up questions understand prior context
- ✅ Example: "What about profitability?" after "What's revenue?"
- ✅ History cleared between sessions (or persisted to SQLite)
- ✅ Max conversation length: 10 turns

---

## Phase 5: Frontend

### Task 5.1: Build React chat UI
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Chat interface with message history
- ✅ Input field + Send button
- ✅ Displays user messages + AI responses
- ✅ Shows loading state while generating
- ✅ Auto-scrolls to latest message
- ✅ Responsive design (mobile-friendly)

**UI Components:**
- Chat message bubbles (user right, assistant left)
- Source panel below answer (ticker, doc type, date, link)
- Finance data cards (optional: show stock price, key metrics)
- Status indicator (backend ready, embedded count)

### Task 5.2: Source attribution & finance-specific cards
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Each answer shows source documents with metadata
- ✅ Finance cards display: ticker, company name, key metrics
- ✅ Stock data card shows: price, 52-week range, YTD return
- ✅ Company cards show: sector, market cap (if available)
- ✅ Links to SEC EDGAR or external sources

**Card Design:**
```
┌─ AAPL (Apple Inc.) ─────────────────┐
│ Price: $238.50 | 52W: $157-$251     │
│ Market Cap: $2.3T | P/E: 28.5x      │
│ Sector: Technology                   │
│ Source: 10-K 2024, Stock Data        │
│ 🔗 View SEC Filing                   │
└────────────────────────────────────────┘
```

### Task 5.3: Financial dashboard & compare feature
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Optional side panel showing latest ingested data
- ✅ Quick company search with metrics
- ✅ Compare 2 companies: side-by-side financials
- ✅ Key metrics: Revenue, Net Income, Margins, ROE
- ✅ Chart widget showing price trend (optional, using Chart.js)

---

## Phase 6: Testing & Iteration

### Task 6.1: Create test queries
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ 20+ realistic finance questions covering:
  - Single company metrics (revenue, profitability, growth)
  - Multi-company comparisons (Tesla vs Ford vs Toyota)
  - Trend analysis (profit margin over time)
  - Economic indicators (Fed policy, inflation impact)
  - News-based questions (recent earnings, market events)
- ✅ Expected answers documented
- ✅ Retrieval quality measured (manual scoring)

**Test Queries File:**
```yaml
# test_queries.yaml
- query: "What was Apple's revenue in 2024?"
  expected_sources: ["AAPL 10-K 2024"]
  expected_metrics: ["Revenue", "$391.0B"]
  
- query: "How does Tesla profitability compare to Ford?"
  expected_sources: ["TSLA 10-K", "F 10-K"]
  expected_comparison: ["Net margin", "ROE", "EPS"]
  
- query: "What's the Fed's current stance on interest rates?"
  expected_sources: ["FOMC statement", "Fed data"]
  expected_elements: ["Fed Funds Rate", "inflation", "outlook"]
```

### Task 6.2: Retrieval quality evaluation
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Run 10 test queries, manually score retrieval (0-5)
- ✅ Document which chunks were returned for each query
- ✅ Identify retrieval failures (irrelevant chunks)
- ✅ Measure: Precision@5, recall, coverage
- ✅ Improvement recommendations (chunking, embedding model, filters)

**Scoring Template:**
```
Query: "Apple revenue trend 2022-2024"
Retrieved Chunks:
1. [Score: 5] Apple 10-K 2024 Revenue section ✅
2. [Score: 4] Apple 10-Q Q4 2024 Revenue ✅
3. [Score: 3] Apple earnings call transcript
4. [Score: 2] Apple market cap (less relevant)
5. [Score: 1] Steve Jobs history (irrelevant)

Precision@5: 0.8 (4/5 relevant)
Improvement: Better filtering for "trend" queries
```

### Task 6.3: Answer quality evaluation
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Manually score 10 AI responses (0-5)
- ✅ Check: factual accuracy, grounding in sources, clarity
- ✅ Identify hallucinations or unsupported claims
- ✅ Measure: does LLM cite sources correctly?
- ✅ Document: LLM model used, temperature, performance

---

## Phase 7: Deployment & Polish

### Task 7.1: Prepare for cloud deployment
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ Backend ready for Railway/Heroku (or keep local)
- ✅ Frontend ready for Vercel
- ✅ Environment variables documented (.env.example)
- ✅ Database can be exported/imported
- ✅ Docker setup (optional, for easier deployment)

### Task 7.2: Polish & documentation
**Owner:** Claude Code  
**Acceptance Criteria:**
- ✅ README updated with features, architecture, usage
- ✅ Quickstart guide (5 steps to run locally)
- ✅ Data sources documented (APIs, credentials needed)
- ✅ Known limitations & future improvements listed
- ✅ Code commented (especially finance-specific logic)

---

## Success Metrics

- ✅ **Retrieval Quality:** Top-5 chunks are relevant for 80% of queries
- ✅ **Answer Quality:** AI answers cite sources, no hallucinations
- ✅ **Latency:** Query → Answer in <3s (retrieval + generation)
- ✅ **Data Coverage:** 10+ companies, 100+ financial documents ingested
- ✅ **User Experience:** Clean UI, clear source attribution, finance cards

---

## Implementation Notes for Claude Code

### Guardrails
- **Finance accuracy first:** Always verify financial metrics make sense
- **Source tracking:** Every number in an answer must trace back to a retrieved chunk
- **No hallucinations:** If data is missing, say so explicitly
- **Rate limiting:** Respect API limits (SEC, Yahoo Finance, NewsAPI)

### Freedom & Exploration
- **Feel free to:**
  - Add more finance data sources (Earnings calls, insider trading, options data)
  - Optimize chunking strategy based on retrieval quality
  - Experiment with different embedding models
  - Add UI enhancements (charts, comparisons, filters)
  - Improve LLM prompt tuning for finance domain

- **Don't need to ask for:**
  - Architecture changes within the defined stack
  - New library additions (as long as they're Python/JavaScript standard)
  - Database schema tweaks for better performance
  - UI component additions

### When to Check Back
- If financial data is ambiguous or conflicting
- If retrieval quality <70% (help debug chunking strategy)
- If you want to add a major new data source (earnings calls, options, crypto)
- If you hit API rate limits or need workarounds

---

## Timeline Estimate

| Phase | Tasks | Est. Time |
|-------|-------|-----------|
| 1 | Project setup | 30 mins |
| 2 | Data ingestion (all sources) | 3-4 hours |
| 3 | Embedding & search | 1-2 hours |
| 4 | Backend API | 2-3 hours |
| 5 | Frontend | 2-3 hours |
| 6 | Testing & iteration | 1-2 hours |
| 7 | Deployment & polish | 1 hour |
| **Total** | | **11-16 hours** |

---

## File Checklist

- [ ] `README.md` - Main documentation
- [ ] `FINANCE_RAG_BUILD.md` - This file
- [ ] `requirements.txt` - Python dependencies
- [ ] `backend/app.py` - FastAPI server
- [ ] `backend/retrieval.py` - Vector search logic
- [ ] `backend/config.py` - Configuration
- [ ] `scripts/ingest_sec_filings.py` - SEC data ingestion
- [ ] `scripts/ingest_stock_data.py` - Stock market data
- [ ] `scripts/ingest_fed_data.py` - Economic indicators
- [ ] `scripts/chunk_finance_data.py` - Custom chunking
- [ ] `scripts/embed_all.py` - Embedding orchestrator
- [ ] `frontend/src/App.jsx` - React chat UI
- [ ] `frontend/src/App.css` - Styling
- [ ] `frontend/package.json` - Frontend dependencies
- [ ] `data/public_kb.db` - SQLite database (generated)

