# Web Analytics Dashboard

Full-stack dashboard that finds and displays web references to [visaonchainanalytics.com](https://visaonchainanalytics.com), showing who references it and how much traction it gets.

## Tech Stack

- **Backend:** Python, FastAPI, SQLite
- **Frontend:** React, TypeScript, Vite, Tailwind CSS, Recharts, TanStack Table
- **Analysis:** VADER sentiment analysis, heuristic domain quality scoring

## Data Sources

All free, no API keys required:

| Source | Method |
|--------|--------|
| Google / DuckDuckGo | HTML search scraping |
| Reddit | Public JSON API |
| Twitter/X | Nitter instance scraping |
| CommonCrawl | CDX API (12 historical indexes) |
| Wayback Machine | CDX API |

## Quick Start

```bash
# Backend
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
python app.py

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

Or on Windows, just run `run.bat` from the project root.

- **Frontend:** http://localhost:5173
- **API docs:** http://localhost:8000/docs

## Pages

- **Dashboard** — Stat cards, mentions over time, top referrers, source breakdown, sentiment gauge
- **Mentions** — Filterable/sortable table of all discovered references with sentiment scores
- **Backlinks** — Backlink table with domain quality scores and quality distribution
- **Collection** — Trigger new collection runs, monitor progress, view run history

## Tests

```bash
cd backend
venv\Scripts\python -m pytest tests/ -v
```
