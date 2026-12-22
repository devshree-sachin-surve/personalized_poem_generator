# VerseCraft — Personalized Poem Generator

A complete Python + FastAPI web application implementing an end-to-end HTTP API workflow for generating, versioning, editing, regenerating, and exporting personalized poems as **PDF**, **Markdown**, or **plain text**.

## Included Improvisations
- **Strict Pydantic validation (`422`)**: Rejects incompatible constraints (e.g., `haiku` with a 4-stanza `ABAB` scheme) and caps input lengths.
- **Versioned drafts (SQLite)**: Every generated, edited, or regenerated poem is stored in `poems.db` with `poem_id` and incrementing `version` so nothing is overwritten.
- **Feedback-guided regeneration**: `POST /api/poem/regenerate` accepts `parent_poem_id` and optional `feedback` (e.g., *"make the ending sharper"*).
- **Structured JSON output**: Returns `title`, `poem`, `stanzas`, `figures_used`, `warnings`, and metadata.
- **Editorial PDF export**: `POST /api/poem/export/pdf` exports the *current edited text* (not a stale cache) with serif typography, generous spacing, and metadata footer using ReportLab.
- **Bonus formats**: One-click **Copy Markdown** and **Download .txt** plus **Surprise Me** presets.
- **Graceful fallback**: Works out of the box with no API key using a built-in poetic generator; plug in `OPENAI_API_KEY` in `.env` for live LLM generation.

## Project Structure
```text
personalized_poem_generator/
├── app/
│   ├── __init__.py
│   ├── config.py        # Settings & env vars
│   ├── db.py            # SQLite persistence (poems & poem_versions)
│   ├── schemas.py       # Pydantic request/response models & validation
│   ├── llm.py           # OpenAI-compatible async httpx client + mock fallback
│   ├── pdf_export.py    # Editorial PDF generator (ReportLab)
│   ├── main.py          # FastAPI routes & static UI serving
│   ├── static/
│   │   ├── app.js       # Frontend state, HTTP calls, editing, presets, export
│   │   └── styles.css   # Warm editorial desktop/mobile UI
│   └── templates/
│       └── index.html   # Single-page UI
├── .env.example
├── requirements.txt
└── README.md
```

## Quick Start
```bash
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # Optional: add OPENAI_API_KEY
uvicorn app.main:app --reload
```
Open `http://127.0.0.1:8000` in your browser, or explore the interactive Swagger docs at `http://127.0.0.1:8000/docs`.
