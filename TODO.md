# Finance RAG POC - Task Tracker

## Phase 1: Project Setup ⚙️

### [1.1] Initialize repo structure
- [ ] Create directory structure (backend/, frontend/, scripts/, data/, docs/)
- [ ] Initialize git repo with .gitignore (Python, Node, build artifacts)
- [ ] Create README.md with quickstart instructions
- [ ] Create requirements.txt with core dependencies
- [ ] Create frontend/package.json
- [ ] Create .env.example with required variables

**Priority:** 🔴 CRITICAL  
**Est. Time:** 30 mins  
**Owner:** Claude Code  

---

### [1.2] Set up Python environment & dependencies
- [ ] Create virtual environment setup instructions
- [ ] Install: fastapi, uvicorn, sqlite3, requests, yfinance
- [ ] Install: anthropic (for Claude API), ollama (if using local LLM)
- [ ] Test imports work correctly
- [ ] Document Python version requirement (3.10+)

**Priority:** 🔴 CRITICAL  
**Est. Time:** 15 mins  
**Owner:** Claude Code  

---

## Phase 2: Data Ingestion 📊

### [2.1] Set up SQLite database with vector support
- [ ] Create `scripts/setup_db.py`
- [ ] Define schema: documents table (id, title, content, source, ticker, date, url)
- [ ] Define schema: chunks table (id, doc_id, chunk_text, embedding, metadata)
- [ ] Create indexes on: source, ticker, date for fast filtering
- [ ] Test database creation at `data/public_kb.db`
- [ ] Verify tables created successfully

**Acceptance Criteria:**
```sql
-- documents table columns:
id (PK), title, content, source (wikipedia/sec/stock/fed/news),
ticker (nullable), date, url, created_at

-- chunks table columns:
id (PK), doc_id (FK), chunk_text, embedding (BLOB), 
doc_type (10-K/10-Q/earnings/news), company_name, period_date
```

**Priority:** 🔴 CRITICAL  
**Est. Time:** 45 mins  
**Owner:** Claude Code  

---

### [2.2] SEC Edgar filing ingestion
- [ ] Create `scripts/ingest_sec_filings.py`
- [ ] Fetch 10-K filings for 10 companies (AAPL, MSFT, TSLA, GOOGL, AMZN, JPM, BAC, GS, WMT, KO)
- [ ] Extract from SEC EDGAR API (no auth required)
- [ ] Parse filing text and extract key sections: MD&A, Risk Factors, Financial Statements
- [ ] Store in documents table: ticker, filing_date, full_text, url to SEC
- [ ] Implement rate limiting (1 request/sec) to respect SEC limits
- [ ] Log progress (files downloaded, failures)
- [ ] Target: 10+ filings (mix of 10-K and 10-Q)

**Data Points to Extract:**
- Ticker symbol
- Company name
- Filing type (10-K, 10-Q)
- Fiscal period
- Filing date
- Full text (1000s of lines)
- CIK, Accession Number (for SEC link)

**Implementation Notes:**
```python
# SEC EDGAR URL pattern:
# https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type=10-K&dateb=&owner=exclude&count=100

# Parsing: Use form parser for XBRL/HTML
# Focus on extracting readable sections (not tables initially)
```

**Priority:** 🔴 CRITICAL  
**Est. Time:** 2 hours  
**Owner:** Claude Code  

---

### [2.3] Stock market data ingestion
- [ ] Create `scripts/ingest_stock_data.py`
- [ ] Use yfinance to fetch 2 years of historical data for 20 companies
- [ ] Download: OHLCV (open, high, low, close, volume) + calculated metrics
- [ ] Calculate additional metrics: 52-week high/low, YTD return, volatility
- [ ] Convert to narrative chunks (not raw CSV rows)
- [ ] Store in documents table as "stock_data" source
- [ ] Target: 100+ chunks (one chunk = ~1 month of data summary)

**Chunk Format Example:**
```
"Apple Inc. (AAPL) - December 2024
Price Range: $238.50 - $251.73
Closing Price: $251.34 (+8.2% month-over-month)
Trading Volume: 2.8B shares | Daily Avg: 52.3M
YTD Performance: +12.4%
52-Week Range: $157.41 - $251.73
Volatility (30-day): 18.2%
Technical Levels: Resistance at $252, Support at $238"
```

**Companies to Include:**
Large Cap: AAPL, MSFT, GOOGL, AMZN, NVDA, META, TSLA
Finance: JPM, BAC, GS, WFC
Consumer: WMT, KO, PG, MCD, HD

**Priority:** 🟡 HIGH  
**Est. Time:** 1.5 hours  
**Owner:** Claude Code  

---

### [2.4] Federal Reserve & economic data ingestion
- [ ] Create `scripts/ingest_fed_data.py`
- [ ] Fetch latest FOMC statements (last 12 months) from Federal Reserve website
- [ ] Fetch Fed Funds Rate, inflation (CPI), unemployment (BLS API)
- [ ] Fetch Treasury yield curve
- [ ] Parse economic calendar (expected vs actual results)
- [ ] Store in documents table as "fed_data" source
- [ ] Target: 50+ chunks

**Data Sources:**
- FRED API (free): https://fred.stlouisfed.org/docs/api/
- Fed.gov: https://www.federalreserve.gov/newsevents/pressreleases/
- BLS: https://www.bls.gov/developers/api_python.htm

**Chunk Format Example:**
```
"Federal Reserve - FOMC Decision (January 29, 2025)
Fed Funds Rate: 4.25% - 4.50% (held steady)
Inflation (PCE): 2.4% YoY (down from 2.8%)
Unemployment: 3.9% (up from 3.7%)
Key Points:
- Rate cuts could resume if inflation continues to decline
- Labor market cooling moderating
- Geopolitical risks to growth
Next Meeting: March 18-19, 2025"
```

**Priority:** 🟡 HIGH  
**Est. Time:** 1.5 hours  
**Owner:** Claude Code  

---

### [2.5] Financial news ingestion
- [ ] Create `scripts/ingest_financial_news.py`
- [ ] Fetch news from NewsAPI (free tier: 100 req/day)
- [ ] Filter for finance/market keywords
- [ ] Extract ticker mentions using regex
- [ ] Deduplicate near-identical articles
- [ ] Store in documents table as "news" source with ticker_mentions
- [ ] Target: 100+ news articles (last 30 days)

**Filters & Keywords:**
```python
keywords = [
    'earnings', 'revenue', 'profit', 'stock', 'market', 'IPO',
    'fed', 'inflation', 'rates', 'economy', 'recession',
    'acquisition', 'merger', 'bankruptcy', 'dividend'
]
```

**Chunk Format Example:**
```
"Apple Reports Record Q4 2024 Earnings - January 30, 2025
Revenue: $119.6B (+2.4% YoY)
Earnings Per Share: $2.18 (beat expectations)
Key Points:
- iPhone sales strong in holiday quarter
- Services segment grew 14% YoY
- Guidance: expects modest growth in 2025
- Stock reaction: +3.2% in after-hours trading
Source: CNBC | Ticker Mentioned: AAPL"
```

**Priority:** 🟡 HIGH  
**Est. Time:** 1 hour  
**Owner:** Claude Code  

---

### [2.6] Finance-aware chunking strategy
- [ ] Create `scripts/chunk_finance_data.py`
- [ ] Implement financial table detection (don't split mid-table)
- [ ] Implement section preservation (MD&A, Risk Factors stay together)
- [ ] Create metadata enrichment: ticker, doc_type, period, company_name
- [ ] Test chunking on 5 sample documents
- [ ] Document chunking rules in docs/FINANCE_DOMAIN.md
- [ ] Verify average chunk size: 350-600 tokens

**Chunking Rules:**
```python
# Rule 1: Preserve financial tables
# "Balance Sheet June 30, 2024 vs June 30, 2023: Assets $100B vs $95B" = ONE chunk

# Rule 2: Include context headers
# Every chunk starts with: "[Company] [Doc Type] [Period] | [Section]"

# Rule 3: Metrics are self-contained
# "Operating Margin 2024: 28.5% (up from 27.2% in 2023)"
# Chunk includes: metric name, current, prior year, change

# Rule 4: Risk/MD&A stay cohesive
# Don't split "supply chain risk" from "mitigation measures"

# Rule 5: Deduplicate
# If same metric appears in 10-K and 10-Q, keep the more recent one
```

**Priority:** 🟡 HIGH  
**Est. Time:** 1 hour  
**Owner:** Claude Code  

---

## Phase 3: Embedding & Vector Search 🔍

### [3.1] Embed all chunks with local Ollama
- [ ] Create `scripts/embed_all.py`
- [ ] Verify Ollama running with `nomic-embed-text` model
- [ ] Embed all chunks from database
- [ ] Store embeddings as BLOB in chunks table
- [ ] Skip already-embedded chunks
- [ ] Log progress every 50 embeddings
- [ ] Handle failures gracefully (log, skip)
- [ ] Total expected: 500-1000 chunks embedded

**Performance Targets:**
- ~100 embeddings/min on laptop
- Total time: 5-10 mins
- Memory usage: <1GB

**Priority:** 🔴 CRITICAL  
**Est. Time:** 1 hour  
**Owner:** Claude Code  

---

### [3.2] Implement hybrid vector search
- [ ] Create retrieval functions in `backend/retrieval.py`
- [ ] Implement cosine similarity search
- [ ] Implement BM25 keyword search
- [ ] Combine scores: 0.7 * vector_sim + 0.3 * bm25_score
- [ ] Add metadata filtering: ticker, doc_type, date_range
- [ ] Implement top-k retrieval (default k=5)
- [ ] Add ranking/reranking by relevance
- [ ] Performance target: <500ms per query

**Search Function Signature:**
```python
def search(
    query: str,
    k: int = 5,
    ticker_filter: list[str] = None,
    doc_type_filter: list[str] = None,
    date_range: dict = None
) -> list[dict]:
    """
    Returns:
    [
        {
            'chunk_text': '...',
            'document': {'title': '...', 'ticker': 'AAPL', 'date': '...'},
            'relevance_score': 0.87,
            'metadata': {...}
        },
        ...
    ]
    """
```

**Priority:** 🔴 CRITICAL  
**Est. Time:** 1.5 hours  
**Owner:** Claude Code  

---

## Phase 4: Backend API 🚀

### [4.1] Set up FastAPI server
- [ ] Create `backend/app.py` with FastAPI app
- [ ] Configure CORS (allow localhost:3000)
- [ ] Load environment variables from .env
- [ ] Set up logging (DEBUG level locally)
- [ ] Create health check endpoint GET /status
- [ ] Implement error handling middleware
- [ ] Create /docs endpoint for API documentation

**Key Endpoints Setup:**
```python
@app.get("/health")
@app.get("/status")  # Returns: doc_count, chunk_count, embedded_count, model_loaded
@app.post("/ask")
@app.get("/search")  # Debug endpoint
```

**Priority:** 🔴 CRITICAL  
**Est. Time:** 45 mins  
**Owner:** Claude Code  

---

### [4.2] Implement RAG retrieval endpoint
- [ ] Create POST /ask endpoint
- [ ] Accept: query, optional filters (ticker, doc_type, date_range)
- [ ] Call retrieval.search() with filters
- [ ] Return: chunks + sources + relevance scores
- [ ] Handle empty results gracefully
- [ ] Measure and return retrieval_time
- [ ] Test with 5 sample queries

**Request/Response:**
```python
# POST /ask
{
    "query": "What's Tesla's profitability trend?",
    "ticker_filter": ["TSLA"],
    "doc_type_filter": ["10-K", "10-Q"],
    "date_range": {"start": "2023-01-01", "end": "2025-01-01"}
}

# Response
{
    "chunks": [
        {
            "text": "...",
            "document": {"title": "...", "ticker": "TSLA", "date": "..."},
            "relevance_score": 0.87
        },
        ...
    ],
    "retrieval_time": 0.32
}
```

**Priority:** 🔴 CRITICAL  
**Est. Time:** 1 hour  
**Owner:** Claude Code  

---

### [4.3] Implement LLM generation
- [ ] Create POST /ask full endpoint with generation
- [ ] Support dual backends:
  - Option 1: Local Ollama (mistral model)
  - Option 2: Claude API (for better quality)
- [ ] Create system prompt for finance domain
- [ ] Ensure answers cite sources
- [ ] Set temperature & top-p for accuracy
- [ ] Measure generation_time
- [ ] Handle LLM failures gracefully

**System Prompt:**
```
You are a financial analyst. Answer questions about companies, 
markets, and economics using ONLY the provided context.

RULES:
1. Ground ALL statements in retrieved data (cite sources)
2. Include specific numbers with their source (e.g., "Apple 10-K 2024")
3. If data is missing, explicitly say so
4. Compare metrics across periods if analyzing trends
5. Highlight anomalies or risks
6. For stock questions, include fundamentals + technical data if available
7. Be concise but comprehensive
```

**Priority:** 🟡 HIGH  
**Est. Time:** 1.5 hours  
**Owner:** Claude Code  

---

### [4.4] Multi-turn conversation support
- [ ] Store conversation history in memory (dict with conversation_id)
- [ ] Support follow-up questions with context
- [ ] Example: "What about profitability?" understands "Apple" from prior turn
- [ ] Return conversation_id for client to track
- [ ] Max history: 10 turns per conversation
- [ ] Optional: persist to SQLite for session recovery

**Priority:** 🟡 MEDIUM  
**Est. Time:** 1 hour  
**Owner:** Claude Code  

---

## Phase 5: Frontend 🎨

### [5.1] Build React chat UI
- [ ] Create-react-app or Vite setup
- [ ] Build ChatWidget component (messages + input)
- [ ] Message bubbles: user right, assistant left
- [ ] Loading state while generating
- [ ] Auto-scroll to latest message
- [ ] Responsive design (mobile-friendly)
- [ ] Test with sample messages

**Components:**
- ChatContainer
- MessageBubble (user/assistant)
- InputBox (with Send button)
- SourcePanel (shows retrieved documents)
- StatusBar (backend health, doc count)

**Priority:** 🟡 HIGH  
**Est. Time:** 2 hours  
**Owner:** Claude Code  

---

### [5.2] Source attribution & finance cards
- [ ] Display retrieved sources below each answer
- [ ] Show: ticker, company name, doc type, date, link to SEC
- [ ] Create FinancialCard component for metrics
- [ ] Show: price, 52-week range, YTD return, P/E ratio
- [ ] Make cards clickable (open SEC EDGAR, Yahoo Finance)
- [ ] Style with finance-appropriate colors/icons

**Card Design:**
```
┌─ AAPL (Apple Inc.) ──────────────────┐
│ Price: $238.50 | 52W: $157-$251      │
│ Market Cap: $2.3T | P/E: 28.5x       │
│ Sector: Technology | Volume: 52.3M   │
│ 🔗 SEC Filing | 🔗 Yahoo Finance      │
└──────────────────────────────────────┘
```

**Priority:** 🟡 HIGH  
**Est. Time:** 1.5 hours  
**Owner:** Claude Code  

---

### [5.3] Filters & advanced search UI
- [ ] Add sidebar with filter options
- [ ] Filter by: ticker, doc type (10-K, 10-Q, news, fed), date range
- [ ] Live ticker search (autocomplete with company names)
- [ ] Save recent searches
- [ ] Compare feature: select 2+ companies side-by-side
- [ ] Optional: chart showing stock price trend

**Priority:** 🟢 LOW (Phase 2)  
**Est. Time:** 2 hours  
**Owner:** Claude Code  

---

## Phase 6: Testing & Iteration ✅

### [6.1] Create test query suite
- [ ] Create `tests/test_queries.yaml` with 20+ realistic questions
- [ ] Cover: single company, multi-company, trends, economic data, news
- [ ] Document expected sources for each query
- [ ] Create test runner that executes queries and logs results
- [ ] Target coverage:
  - 5 single-company queries (revenue, profitability, growth)
  - 5 multi-company comparisons (Tesla vs Ford vs Toyota)
  - 5 trend queries (margin improvement over 3 years)
  - 5 economic queries (Fed policy, inflation impact)

**Priority:** 🟡 HIGH  
**Est. Time:** 1 hour  
**Owner:** Claude Code  

---

### [6.2] Evaluate retrieval quality
- [ ] Run 10 test queries manually
- [ ] Score retrieved chunks (0-5 relevance)
- [ ] Calculate metrics: Precision@5, recall
- [ ] Identify failure modes (irrelevant chunks)
- [ ] Document: improvement recommendations
- [ ] Target: >80% of top-5 chunks relevant
- [ ] If <70%, iterate on chunking/embedding strategy

**Scoring Template:**
```
Query: "Apple revenue trend 2022-2024"
Retrieved Chunks:
1. [Score: 5] Apple 10-K 2024 revenue breakdown
2. [Score: 4] Apple 10-Q Q4 2024
3. [Score: 3] Apple earnings call
4. [Score: 2] Apple market cap (less relevant)
5. [Score: 0] Steve Jobs biography (irrelevant)

Precision@5: 0.6 (3/5 relevant)
Improvement: Better filtering for financial documents
```

**Priority:** 🟡 HIGH  
**Est. Time:** 1.5 hours  
**Owner:** Claude Code  

---

### [6.3] Evaluate answer quality
- [ ] Run 10 test queries end-to-end
- [ ] Score AI responses (0-5):
  - Factual accuracy
  - Source citation
  - Clarity & conciseness
  - Relevance
- [ ] Check for hallucinations (unsupported claims)
- [ ] Verify numbers match retrieved sources
- [ ] Document: LLM model used, temperature, performance
- [ ] Target: >4.0 average score

**Priority:** 🟡 HIGH  
**Est. Time:** 1.5 hours  
**Owner:** Claude Code  

---

## Phase 7: Deployment & Polish 📦

### [7.1] Prepare for cloud deployment
- [ ] Create Dockerfile (optional, for easier deployment)
- [ ] Set up environment variables (.env.example)
- [ ] Test backend on Railway or local port 8000
- [ ] Build frontend for production (npm run build)
- [ ] Verify database can be exported/imported
- [ ] Document deployment steps

**Priority:** 🟢 MEDIUM  
**Est. Time:** 1 hour  
**Owner:** Claude Code  

---

### [7.2] Final documentation & polish
- [ ] Update README.md with:
  - Features overview
  - Quick start (5 steps)
  - Architecture diagram
  - Data sources & setup
  - API documentation
  - Known limitations
- [ ] Add code comments (especially finance logic)
- [ ] Create FINANCE_DOMAIN.md guide
- [ ] Create DATA_SOURCES.md with API setup
- [ ] Verify all code is clean & follows style guide

**Priority:** 🟡 MEDIUM  
**Est. Time:** 1 hour  
**Owner:** Claude Code  

---

## Success Metrics 🎯

- [ ] Retrieval quality: >80% of top-5 chunks relevant
- [ ] Answer quality: >4.0/5 score on manual evaluation
- [ ] Latency: Query → Answer in <3 seconds
- [ ] Data coverage: 10+ companies, 100+ documents
- [ ] Zero hallucinations in test queries
- [ ] All test queries return sources

---

## Notes for Claude Code

### You Own the Build
- Execute all tasks autonomously
- Make architecture decisions within guardrails
- Optimize for accuracy over speed (finance domain is high-stakes)
- Don't delegate back to user unless blocked

### When to Iterate
- Retrieval <70% quality → debug chunking strategy
- Answer quality <3.5/5 → tweak LLM prompt
- Latency >5s → profile & optimize
- New data sources → add without asking (within phase scope)

### Key Finance Domain Rules
1. **Accuracy first** - verify all numbers make sense
2. **Source tracking** - every claim traces back to a chunk
3. **No assumptions** - if data is missing, say so
4. **Context matters** - same metric can mean different things (net margin % vs $amount)

---

## Completed Tasks ✓

- [ ] (nothing yet - ready to start!)

