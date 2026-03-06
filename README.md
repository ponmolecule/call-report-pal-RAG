# Call Report Pal

> AI-powered chat interface for FDIC bank Call Report data, powered by Claude.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red?style=flat-square&logo=streamlit)
![Claude](https://img.shields.io/badge/Claude-Sonnet%204.6-orange?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## What It Does

Call Report Pal lets you ask plain-English questions about a bank's quarterly FDIC Call Report data and get answers grounded in the actual filed numbers — no hallucinated figures, no stale training data.

Under the hood it uses **Retrieval-Augmented Generation (RAG)**: rather than feeding an entire Call Report into an AI, the app indexes the data as searchable text chunks, retrieves only what's relevant to your question, and passes that context to Claude for a precise, expert-level answer.

**Current bank:** JPMorgan Chase Bank, N.A. (FDIC Cert 628)  
**Data source:** [FDIC Public API](https://banks.data.fdic.gov/docs/) — free, no API key required  
**AI model:** Claude claude-sonnet-4-6 via Anthropic API

---

## Screenshots

```
┌─────────────────────┬──────────────────────────────────────────────────────┐
│  FDIC · FFIEC 031   │  JPMorgan Chase Bank, N.A.                           │
│  Call Report Pal    │  AI-Powered Call Report Analysis · Powered by Claude  │
│  ───────────────    │  ● LIVE DATA   GSIB   WELL-CAPITALIZED               │
│  CONFIG             │                                                        │
│  Quarters: [8]      │  TOTAL ASSETS  CET1    NIM     ROA     NET INCOME     │
│  [Refresh Data]     │  $3.4T         15.3%   2.71%   1.16%   $49.6B        │
│                     │                                                        │
│  SAMPLE QUERIES     │  ┌─ ANALYTICS ─── BALANCE SHEET ─── CHAT ──────────┐ │
│  [CET1 trend?]      │  │  NIM & ROA Trend   │  Capital Ratios (Basel III) │ │
│  [How has NIM...]   │  │  ~~~~~~~~~~~~~~~~~ │  ═══════════════════════════ │ │
│  [Loan portfolio]   │  │  Deposit Mix Trend │  Loan Portfolio Mix         │ │
│  ...                │  └────────────────────────────────────────────────┘ │
└─────────────────────┴──────────────────────────────────────────────────────┘
```

---

## Features

- **Live data** — pulls directly from the FDIC public API on load; always current
- **Chat interface** — multi-turn conversation with memory of prior questions
- **4 Plotly charts** — NIM/ROA trend, Basel III capital ratios with threshold lines, deposit composition over time, loan portfolio donut
- **Balance sheet table** — Schedule RC metrics across up to 8 quarters side-by-side
- **Key metrics dashboard** — 6 live KPI cards with quarter-over-quarter deltas
- **Bloomberg-style UI** — dark navy theme, IBM Plex Mono/Sans, amber accents
- **Sidebar sample questions** — one-click prompts for common Call Report queries

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      User Question                       │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│              data_fetcher.py                             │
│   FDIC Public API → raw quarterly financial data         │
│   Schedules: RC, RI, RC-R, RC-C                         │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│              processor.py                                │
│   Raw numbers → readable text chunks                     │
│   e.g. "Capital Q 09/2024. CET1: 15.3%. T1: 16.1%..."  │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│              rag_engine.py                               │
│   TF-IDF index → retrieve top-5 relevant chunks          │
│   → Claude (claude-sonnet-4-6) → grounded answer         │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│              app.py (Streamlit)                          │
│   Charts · Dashboard · Chat UI                           │
└─────────────────────────────────────────────────────────┘
```

**Why TF-IDF instead of embeddings?**  
TF-IDF is deterministic, lightweight, and requires no additional API calls. For structured financial text where key terms (`CET1`, `NIM`, `ALLL`, `DEPDOM`) are highly diagnostic, it performs well. A production upgrade would swap in vector embeddings for semantic retrieval.

---

## Getting Started

### Prerequisites

- Python 3.10+
- An [Anthropic API key](https://console.anthropic.com/)

### Install

```bash
git clone https://github.com/your-username/call-report-pal.git
cd call-report-pal
pip install -r requirements.txt
```

### Run locally

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501). When prompted, paste your Anthropic API key.

---

## Deploy to Streamlit Cloud

1. Fork or push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New App**
3. Select your repo, set main file to `app.py`, click **Deploy**
4. In **App settings → Secrets**, add:

```toml
ANTHROPIC_API_KEY = "sk-ant-YOUR-KEY-HERE"
```

Your app will be live at a public URL within ~2 minutes.

---

## File Structure

```
call-report-pal/
├── app.py              # Streamlit UI — charts, dashboard, chat
├── data_fetcher.py     # FDIC API client (no key required)
├── processor.py        # Converts raw data to text chunks for RAG
├── rag_engine.py       # TF-IDF retrieval + Claude answer generation
├── requirements.txt    # Python dependencies
└── README.md
```

---

## Sample Questions

The app includes one-click sidebar prompts. You can also type freely:

| Question | What it probes |
|---|---|
| *What is the CET1 ratio trend?* | Capital adequacy over time |
| *Is the bank well-capitalized under Basel III?* | Threshold comparison |
| *How has NIM evolved over the past 8 quarters?* | Interest rate sensitivity |
| *Break down the loan portfolio composition.* | Schedule RC-C analysis |
| *Compare domestic vs foreign deposit funding.* | Deposit mix / funding risk |
| *What is the ALLL coverage ratio?* | Credit reserve adequacy |
| *How does ROE trend relative to ROA?* | Leverage and profitability |

---

## Limitations & Honest Notes

- **Hallucination is reduced, not eliminated.** RAG grounds Claude in retrieved FDIC data, but the AI still performs the interpretation. Figures it sees in chunks will be accurate; inferences and derived calculations may not be.
- **Retrieval can fail.** TF-IDF may return imperfect chunks for ambiguous queries. If an answer seems off, rephrase the question with specific field names (`CET1`, `NIM`, `ALLL`).
- **Single bank.** This version covers JPMorgan Chase only. Peer group comparisons require the full FDIC universe (see Roadmap).
- **YTD income figures.** Schedule RI fields are year-to-date, not quarterly. Quarter-over-quarter income comparisons require differencing — the app does not do this automatically.

---

## Roadmap

This RAG version is **Phase 1** of a planned 3-layer architecture:

| Phase | Description | Status |
|---|---|---|
| 1 | RAG chat for JPMorgan Chase | ✅ Complete |
| 2 | Deterministic data pipeline — all FDIC schedules, top 20 banks | 🔄 In progress |
| 3 | Peer group classification and benchmarking | ⬜ Planned |
| 4 | Rule-based diagnostic engine (capital, liquidity, deposit flags) | ⬜ Planned |
| 5 | Full FDIC universe (~4,500 banks) | ⬜ Planned |
| 6 | AI narration layer on deterministic outputs | ⬜ Planned |

The architectural goal of the full version: **AI narrates conclusions the code already reached** — eliminating hallucination from the intelligence layer entirely.

---

## Dependencies

| Package | Purpose |
|---|---|
| `streamlit` | Web UI framework |
| `anthropic` | Claude API client |
| `plotly` | Interactive charts |
| `pandas` | Balance sheet table |
| `scikit-learn` | TF-IDF vectorizer |
| `numpy` | Vector similarity scoring |
| `requests` | FDIC API calls |

---

## License

MIT — see [LICENSE](LICENSE) for details.

---

## Acknowledgments

- [FDIC BankFind Suite](https://banks.data.fdic.gov/) for free public access to Call Report data
- [Anthropic](https://www.anthropic.com/) for the Claude API
- FFIEC for the standardized Call Report filing framework

---

*Built as a demonstration of AI-augmented regulatory data analysis. Not affiliated with JPMorgan Chase, the FDIC, or Anthropic.*
