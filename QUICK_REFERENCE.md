# Finance RAG POC - Quick Reference Card

## 📋 What You're Building
**Financial Q&A with Retrieval-Augmented Generation**

User asks → Retrieve relevant financial docs → LLM generates grounded answer → Show sources

---

## 🎯 Core Tasks (Order of Implementation)

| Phase | Task | Time | Status |
|-------|------|------|--------|
| **1** | Project setup (folders, deps) | 30m | 📝 TODO |
| **2a** | SQLite DB schema | 45m | 📝 TODO |
| **2b** | SEC Edgar scraper | 2h | 📝 TODO |
| **2c** | Stock data fetcher | 1.5h | 📝 TODO |
| **2d** | Fed/economic data | 1.5h | 📝 TODO |
| **2e** | News ingestion | 1h | 📝 TODO |
| **2f** | Finance chunking | 1h | 📝 TODO |
| **3** | Embedding with Ollama | 1h | 📝 TODO |
| **4** | Vector search + filters | 1.5h | 📝 TODO |
| **5** | FastAPI backend | 3h | 📝 TODO |
| **6** | React frontend | 3h | 📝 TODO |
| **7** | Testing & iteration | 2h | 📝 TODO |
| **8** | Polish & docs | 1h | 📝 TODO |
| | **TOTAL** | **11-16h** | |

---

## 📁 File Structure (Copy These)

```
From /home/claude/:
├── FINANCE_RAG_BUILD.md        → root (main reference)
├── TODO.md                     → root (task tracker)
├── PROJECT_SUMMARY.md          → root (this summary)
├── requirements.txt            → root
├── backend_app_skeleton.py     → backend/app.py
├── frontend_App_skeleton.jsx   → frontend/src/App.jsx
└── frontend_App_skeleton.css   → frontend/src/App.css
```

---

## 🔧 Setup Commands

```bash
# 1. Create directories
mkdir finance-rag-poc && cd finance-rag-poc
mkdir -p backend frontend/src frontend/public scripts data docs

# 2. Initialize git
git init
cat > .gitignore << 'EOF'
__pycache__/
node_modules/
.env
data/public_kb.db
.vscode/
EOF

# 3. Install Python deps
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 4. Install Ollama (separate step)
# Download from https://ollama.ai
# ollama pull nomic-embed-text
# ollama serve  # Run in separate terminal

# 5. Install Node deps
cd frontend
npm install
npm start  # Run on localhost:3000
```

---

## 🗂️ Data Ingestion Priorities

**Tier 1 (Must Have):**
- [ ] SEC 10-K filings: AAPL, MSFT, GOOGL, AMZN, TSLA (5 companies)
- [ ] Stock data: Last 2 years, all 20 companies
- [ ] Fed data: Last 12 FOMC statements + current rates

**Tier 2 (Nice to Have):**
- [ ] More 10-K filings: JPM, BAC, GS, WMT, KO
- [ ] 10-Q quarterly reports
- [ ] Financial news (NewsAPI)

---

## 🔍 Vector Search Architecture

```python
# Input: User query
query = "Apple revenue trend?"

# Step 1: Embed query with Ollama
query_embedding = ollama_embed(query)  # 384-dim vector

# Step 2: Search SQLite
similar_chunks = sql_cosine_similarity_search(
    query_embedding, 
    top_k=5,
    filters={"ticker": "AAPL", "doc_type": "10-K"}
)

# Step 3: Rank by relevance
# 0.7 * vector_similarity + 0.3 * keyword_match

# Output: Top-5 chunks
```

---

## 🧠 LLM Pipeline

```
User Query
    ↓
[Vector Search] → Retrieve 5 relevant chunks
    ↓
[Format Context] → "Here are 5 relevant documents..."
    ↓
[LLM Prompt] → System: "You are a financial analyst..."
             → User: "Based on ^, answer this question..."
    ↓
[Generate Answer] → Claude/Mistral generates response
    ↓
[Extract Sources] → Pull metadata from chunks
    ↓
[Return] → Answer + Sources + Metrics
```

---

## 💾 Database Schema

```sql
-- documents table
CREATE TABLE documents (
  id INTEGER PRIMARY KEY,
  title TEXT,
  content TEXT,
  source TEXT,          -- 'sec', 'stock', 'fed', 'news'
  ticker TEXT,          -- 'AAPL', 'MSFT', NULL for macro
  date DATE,
  url TEXT,
  created_at TIMESTAMP
)

-- chunks table  
CREATE TABLE chunks (
  id INTEGER PRIMARY KEY,
  doc_id INTEGER FOREIGN KEY,
  chunk_text TEXT,      -- 350-600 tokens
  embedding BLOB,       -- 384-dim vector
  doc_type TEXT,        -- '10-K', '10-Q', 'earnings', 'news'
  company_name TEXT,
  period_date DATE
)
```

---

## 🎨 Frontend Components

```jsx
<App>
  ├── <Header>              // Status, doc count
  ├── <MessagesContainer>
  │   ├── <MessageBubble>   // User/Assistant
  │   ├── <SourcePanel>     // Retrieved chunks
  │   └── <Metadata>        // Timing info
  ├── <InputArea>
  │   ├── <TextField>       // Query input
  │   └── <ExampleQueries>  // Buttons
  └── <StatusBar>
```

---

## 📊 Finance Domain Rules

### Chunking
- **Rule 1:** Tables stay intact (don't split Balance Sheet mid-row)
- **Rule 2:** Include context headers: "[Company] [DocType] [Period]"
- **Rule 3:** Metrics are self-contained (current + prior + change)
- **Rule 4:** Risk/MD&A sections stay together
- **Rule 5:** Deduplicate same metric (keep most recent)

### Answers
- **Ground everything** - Every # has a source
- **Cite clearly** - "Apple 10-K 2024" not just "Apple"
- **Be honest** - "I don't have that data"
- **Compare periods** - YoY, QoQ, trends
- **Flag anomalies** - Unusual changes, risks

---

## ✅ Success Metrics

| Metric | Target |
|--------|--------|
| Retrieval Quality | >80% top-5 chunks relevant |
| Answer Quality | >4.0/5 manual score |
| Latency | <3s total (retrieval + generation) |
| Data Coverage | 10+ companies, 100+ documents |
| Hallucinations | Zero |
| Source Tracking | 100% of claims traced |

---

## 🚀 Example User Conversations

### Query 1: Single Company
```
User: "What's Apple's revenue trend?"
RAG: Retrieves AAPL 10-K 2024, 10-Q Q4, 10-Q Q3
LLM: "Apple revenue grew from $383.3B (2023) to $391.0B (2024), 
      a 2% increase. Q4 2024 showed strong Mac and Services growth.
      [Source: Apple 10-K 2024]"
```

### Query 2: Comparison
```
User: "Compare Tesla and Ford profitability"
RAG: Retrieves TSLA 10-K, F 10-K, stock data
LLM: "Tesla net margin: 10.5% vs Ford 2.1%
      Tesla's higher margins driven by volume + pricing power.
      [Source: TSLA/F 10-K 2024]"
```

### Query 3: Economic
```
User: "What's the Fed doing about inflation?"
RAG: Retrieves latest FOMC statement, Fed Funds rate
LLM: "Fed held rates steady at 4.25-4.50%.
      Inflation (PCE) at 2.4%, down from 2.8%.
      [Source: FOMC Statement Jan 2025]"
```

---

## ⚡ Performance Targets

- **Embedding:** ~100 chunks/min on laptop
- **Vector search:** <500ms per query
- **LLM generation:** <2s for typical query
- **Total latency:** <3s end-to-end
- **Database:** SQLite local (no external DB)

---

## 🔑 API Endpoints

```python
# Main endpoint
POST /ask
{
  "query": "Apple revenue?",
  "ticker_filter": ["AAPL"],
  "doc_type_filter": ["10-K"],
  "date_range": {"start": "2023-01-01", "end": "2025-01-01"}
}

# Returns: answer, sources[], timing

# Status check
GET /status
# Returns: doc_count, chunk_count, ready_status

# Debug search
GET /search?query=...&k=5
# Returns: raw chunks + relevance scores
```

---

## 📚 Key Files to Reference

| File | Purpose |
|------|---------|
| FINANCE_RAG_BUILD.md | Complete reference guide |
| TODO.md | Structured task list |
| backend/app.py | FastAPI server |
| frontend/src/App.jsx | React chat UI |
| scripts/*.py | Data ingestion |

---

## 🎓 Learning Resources

**RAG Concepts:**
- Retrieval: Find relevant documents
- Augmentation: Add context to LLM
- Generation: LLM answers with context

**Finance Domain:**
- SEC EDGAR: https://www.sec.gov/edgar
- 10-K: Annual report
- 10-Q: Quarterly report
- MD&A: Management Discussion & Analysis

---

## 💡 Pro Tips

1. **Start with 5 companies** → expand to 20
2. **Test chunking** → run 5 queries, manually score
3. **Iterate on prompts** → small tweaks = big impact
4. **Monitor latency** → profile bottlenecks
5. **Track sources** → ensure 100% traceability
6. **Error handling** → graceful fails, clear messages

---

## 🆘 Debugging Checklist

- [ ] Backend running? `curl http://localhost:8000/health`
- [ ] Ollama running? `ollama serve` in another terminal
- [ ] Database created? `ls -la data/public_kb.db`
- [ ] Chunks embedded? Check SQLite embedding IS NOT NULL count
- [ ] Frontend connects? Check browser network tab
- [ ] Vector search works? Test with /search endpoint
- [ ] LLM responds? Check Ollama/Claude API logs

---

## 📞 Quick Contact Summary

**You're building:** Finance RAG POC  
**Duration:** 11-16 hours  
**Owner:** Claude Code (autonomous)  
**Tech Stack:** Python/FastAPI + React + SQLite + Ollama  
**Success Criteria:** >80% retrieval, >4.0/5 answers, <3s latency  

Ready to hand off to Claude Code? ✅

