# Finance RAG POC - Project Summary & Handoff Guide

## What You're Building

A **Retrieval-Augmented Generation (RAG) system for financial analysis** that lets users ask questions about:
- Public companies (Apple, Tesla, JP Morgan, etc.)
- Stock market performance
- Economic data (Fed policy, inflation, interest rates)
- Financial news

**Example User Questions:**
- "What's Apple's revenue trend over 3 years?"
- "How does Tesla's profitability compare to Ford?"
- "What's the Fed's current stance on interest rates?"

---

## Project Structure

```
finance-rag-poc/
├── README.md                          # Project overview
├── FINANCE_RAG_BUILD.md              # This comprehensive build document
├── TODO.md                            # GitHub-style task tracker
├── requirements.txt                   # Python dependencies
├── .gitignore                         # Git ignore rules
│
├── backend/
│   ├── app.py                        # FastAPI main server (stub provided)
│   ├── retrieval.py                  # Vector search logic (TODO)
│   ├── config.py                     # Configuration (TODO)
│   └── utils.py                      # Helper functions (TODO)
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx                   # Main React component (stub provided)
│   │   ├── App.css                   # Styling (stub provided)
│   │   └── index.jsx                 # Entry point
│   ├── package.json                  # npm dependencies
│   └── public/
│       └── index.html
│
├── scripts/
│   ├── setup_db.py                   # Create SQLite schema (TODO)
│   ├── ingest_sec_filings.py         # Scrape SEC 10-K/10-Q (TODO)
│   ├── ingest_stock_data.py          # Fetch stock prices & metrics (TODO)
│   ├── ingest_fed_data.py            # Federal Reserve data (TODO)
│   ├── ingest_financial_news.py      # Financial news (TODO)
│   ├── chunk_finance_data.py         # Finance-specific chunking (TODO)
│   └── embed_all.py                  # Embedding orchestrator (TODO)
│
├── data/
│   └── public_kb.db                  # SQLite database (generated)
│
└── docs/
    ├── FINANCE_DOMAIN.md             # Finance domain guidelines (TODO)
    └── DATA_SOURCES.md               # API setup & credentials (TODO)
```

---

## Files Provided to You

I've created **4 starter files** for you to use as templates:

### 1. **FINANCE_RAG_BUILD.md** (Main Build Document)
- Complete architecture overview
- 7 phases with detailed tasks
- Database schema requirements
- Finance domain chunking rules
- Implementation notes for all components

### 2. **TODO.md** (Task Tracker)
- 30+ structured tasks with:
  - Clear acceptance criteria
  - Priority levels (🔴 Critical, 🟡 High, 🟢 Medium/Low)
  - Time estimates
  - Owner: Claude Code
- Organized by phase
- Success metrics at the bottom

### 3. **backend_app_skeleton.py**
- FastAPI boilerplate with:
  - All endpoints defined (POST /ask, GET /status, GET /search)
  - Pydantic models for request/response
  - Database connection helpers
  - Stub functions for retrieval & LLM (TODO)
- Ready to be expanded by Claude Code

### 4. **frontend_App_skeleton.jsx + App.css**
- React chat UI with:
  - Message history
  - Auto-scrolling
  - Source attribution panels
  - Loading states
  - Example query buttons
- Production-quality CSS with:
  - Responsive design
  - Gradient styling
  - Smooth animations
  - Mobile support

### 5. **requirements.txt**
- All Python dependencies pre-listed
- Ready to: `pip install -r requirements.txt`

---

## Quick Start (For You First)

### 1. Create Project Directory
```bash
mkdir finance-rag-poc
cd finance-rag-poc
git init
```

### 2. Copy Skeleton Files
```bash
# Create directory structure
mkdir -p backend frontend scripts data docs frontend/src frontend/public

# Copy provided files
cp backend_app_skeleton.py backend/app.py
cp frontend_App_skeleton.jsx frontend/src/App.jsx
cp frontend_App_skeleton.css frontend/src/App.css
cp FINANCE_RAG_BUILD.md ./
cp TODO.md ./
cp requirements.txt ./
```

### 3. Create .gitignore
```bash
cat > .gitignore <<EOF
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
*.egg-info/

# Node
node_modules/
npm-debug.log
build/
dist/

# IDE
.vscode/
.idea/
*.swp

# Data
data/public_kb.db
.env
.env.local

# OS
.DS_Store
EOF
```

### 4. Create package.json for frontend
```bash
cat > frontend/package.json <<'EOF'
{
  "name": "finance-rag-frontend",
  "version": "0.1.0",
  "private": true,
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-scripts": "5.0.1"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test",
    "eject": "react-scripts eject"
  },
  "eslintConfig": {
    "extends": ["react-app"]
  },
  "browserslist": {
    "production": [">0.2%", "not dead", "not op_mini all"],
    "development": ["last 1 chrome version", "last 1 firefox version", "last 1 safari version"]
  }
}
EOF
```

### 5. Create stub files to complete structure
```bash
# Empty files for structure
touch backend/config.py
touch backend/retrieval.py
touch backend/utils.py
touch scripts/setup_db.py
touch scripts/ingest_sec_filings.py
touch scripts/ingest_stock_data.py
touch scripts/ingest_fed_data.py
touch scripts/ingest_financial_news.py
touch scripts/chunk_finance_data.py
touch scripts/embed_all.py
touch docs/FINANCE_DOMAIN.md
touch docs/DATA_SOURCES.md

# Frontend boilerplate
cat > frontend/src/index.jsx <<'EOF'
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
EOF

cat > frontend/public/index.html <<'EOF'
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Finance RAG</title>
</head>
<body>
  <div id="root"></div>
</body>
</html>
EOF
```

---

## Handing Off to Claude Code

When you're ready to have Claude Code build the project, **give it these instructions:**

```
You are Claude Code. Your job is to implement the Finance RAG POC.

CONTEXT:
- Build document: FINANCE_RAG_BUILD.md (read first!)
- Task list: TODO.md (structured, prioritized tasks)
- Skeleton code: backend/app.py, frontend/src/App.jsx, App.css

YOUR ROLE:
- Execute all tasks in TODO.md autonomously
- You own the build (don't delegate back)
- Make implementation decisions within guardrails
- Optimize for accuracy over speed (finance domain is high-stakes)

CONSTRAINTS:
- Stay within Python/FastAPI/React stack
- Finance accuracy first (verify all numbers)
- Source tracking (every claim traces to a chunk)
- No hallucinations (if data missing, say so)

START HERE:
1. Read FINANCE_RAG_BUILD.md completely
2. Start with Phase 1 (setup) - should be quick
3. Move through Phases 2-4 (data ingestion, backend, frontend)
4. Test & iterate (Phase 6)
5. Deploy & polish (Phase 7)

FREEDOM:
- Add more data sources (earnings calls, options data, etc.)
- Optimize chunking/embedding for better quality
- Enhance UI with charts/comparisons
- Improve LLM prompts for finance domain

WHEN TO CHECK BACK:
- Retrieval quality <70%
- Conflicting financial data
- Need to add major new data source
- API rate limits hit

Estimated total time: 11-16 hours
Work autonomously. Start with Phase 1 setup tasks.
```

---

## What Claude Code Will Do

### Phase 1 (30 mins): Setup
- [x] Directory structure
- [x] Dependencies in requirements.txt
- [ ] Python environment setup
- [ ] Initial git setup

### Phase 2 (3-4 hours): Data Ingestion
- [ ] SQLite database with vector schema
- [ ] SEC EDGAR filing scraper (10+ filings)
- [ ] Stock market data (20 companies, 2 years)
- [ ] Federal Reserve data (rates, inflation, unemployment)
- [ ] Financial news (100+ articles)
- [ ] Finance-aware chunking

### Phase 3 (1-2 hours): Embedding & Search
- [ ] Embed all chunks with Ollama
- [ ] Implement hybrid vector search
- [ ] Metadata filtering

### Phase 4 (2-3 hours): Backend API
- [ ] FastAPI server setup
- [ ] RAG retrieval endpoint
- [ ] LLM generation endpoint
- [ ] Multi-turn conversations

### Phase 5 (2-3 hours): Frontend
- [ ] React chat UI
- [ ] Source attribution cards
- [ ] Finance data display

### Phase 6 (1-2 hours): Testing
- [ ] Create test query suite
- [ ] Evaluate retrieval quality
- [ ] Evaluate answer quality
- [ ] Iterate on chunking/prompts

### Phase 7 (1 hour): Polish
- [ ] Documentation
- [ ] Deployment prep
- [ ] Code cleanup

---

## Key Success Criteria

Claude Code should achieve:

✅ **Retrieval Quality:** >80% of top-5 chunks relevant  
✅ **Answer Quality:** >4.0/5 on manual evaluation  
✅ **Latency:** Query → Answer in <3 seconds  
✅ **Data Coverage:** 10+ companies, 100+ documents  
✅ **Zero Hallucinations:** All claims grounded in sources  

---

## Finance Domain Guidelines

### Chunking Rules
- **Preserve financial tables** - Don't split Balance Sheet mid-row
- **Include context headers** - Every chunk: "[Company] [Doc Type] [Period]"
- **Self-contained metrics** - Metric includes current + prior + change
- **Preserve risk/MD&A** - Keep related sections together
- **Deduplicate** - Same metric in multiple docs → keep most recent

### Answer Generation
1. **Ground everything** - Every number has a source
2. **Cite sources** - "Apple 10-K 2024" not just "Apple"
3. **Say when missing** - "I don't have that data"
4. **Compare periods** - YoY, QoQ, period-over-period
5. **Highlight anomalies** - Unusual trends, risks

---

## Next Steps for You

1. **Create the project structure** (use commands above)
2. **Install dependencies:** `pip install -r requirements.txt`
3. **Install Ollama** (for local embeddings):
   ```bash
   # Download from https://ollama.ai
   # Then: ollama pull nomic-embed-text
   # Then: ollama serve
   ```
4. **Hand off to Claude Code** with the instructions above
5. **Monitor progress** - Claude Code will update tasks in TODO.md

---

## File Locations

All the files you need are in `/home/claude/`:

```
/home/claude/
├── FINANCE_RAG_BUILD.md          ← Main build doc
├── TODO.md                        ← Task tracker
├── requirements.txt               ← Python deps
├── backend_app_skeleton.py        ← FastAPI skeleton
├── frontend_App_skeleton.jsx      ← React skeleton
└── frontend_App_skeleton.css      ← Styling
```

Copy these into your finance-rag-poc directory and Claude Code can begin!

---

## Questions to Answer During Implementation

Claude Code may need to make decisions on:

1. **Which companies to include?** (Suggested: AAPL, MSFT, TSLA, GOOGL, AMZN, JPM, BAC, etc.)
2. **How many years of data?** (Suggested: 2 years for stock, 1 year for filings)
3. **Which LLM backend?** (Suggested: Start with Ollama locally, fallback to Claude API)
4. **Vector DB** (SQLite local is fine for POC)
5. **Deployment target?** (Optional - local is fine for learning)

---

## Success Looks Like

When Claude Code is done, you should have:

```
✅ A working chat interface at localhost:3000
✅ Type: "What's Apple's revenue?" 
✅ Get back: Answer + sources + financial cards
✅ All data from real SEC filings, stock data, Fed reports
✅ Fast retrieval (<500ms) + generation (<2s)
✅ No hallucinations, all claims grounded
✅ Beautiful UI with source attribution
✅ Ready to demo to others
```

---

## Good Luck! 🚀

You're about to build a powerful financial AI assistant. The structure is in place, the scaffolding is ready. Claude Code knows what to do.

Start with Phase 1 setup, then work through the phases systematically. You've got this!

Questions? Check the FINANCE_RAG_BUILD.md file - it has detailed answers to most implementation questions.

Happy building! 📊
