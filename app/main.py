from pathlib import Path
from typing import List
import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles

from app import db
from app.llm import generate_poem
from app.pdf_export import build_poem_pdf
from app.schemas import (
    EditPoemRequest,
    ExportPdfRequest,
    PoemRequest,
    PoemResponse,
    RegenerateRequest,
)

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="VerseCraft — Personalized Poem Generator", version="1.0.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.on_event("startup")
def on_startup() -> None:
    db.init_db()


@app.get("/")
def serve_ui() -> FileResponse:
    return FileResponse(BASE_DIR / "templates" / "index.html")


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/poems", response_model=List[PoemResponse])
def list_poems(limit: int = 10):
    return db.list_recent_poems(limit=min(max(limit, 1), 50))


@app.get("/api/poem/{poem_id}", response_model=PoemResponse)
def get_poem(poem_id: str):
    record = db.get_latest_poem(poem_id)
    if not record:
        raise HTTPException(status_code=404, detail="Poem not found.")
    return record


@app.get("/api/poem/{poem_id}/versions", response_model=List[PoemResponse])
def get_poem_versions(poem_id: str):
    versions = db.list_poem_versions(poem_id)
    if not versions:
        raise HTTPException(status_code=404, detail="Poem not found.")
    return versions


@app.post("/api/poem", response_model=PoemResponse)
async def create_poem_endpoint(payload: PoemRequest):
    try:
        result = await generate_poem(
            character=payload.character,
            poem_type=payload.poem_type,
            figures_of_speech=payload.figures_of_speech,
            rhyme_scheme=payload.rhyme_scheme,
            tone=payload.tone,
            nonce=payload.regenerate_nonce,
        )
    except httpx.HTTPStatusError as exc:
        code = 429 if exc.response.status_code == 429 else 502
        raise HTTPException(status_code=code, detail=f"Upstream LLM error ({exc.response.status_code}).")
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Upstream LLM request timed out or failed.")

    return db.create_poem(
        character=payload.character,
        poem_type=payload.poem_type,
        figures_of_speech=payload.figures_of_speech,
        rhyme_scheme=payload.rhyme_scheme,
        tone=payload.tone,
        title=result["title"],
        poem=result["poem"],
        figures_used=result["figures_used"],
        warnings=result["warnings"],
        source=result["source"],
    )


@app.post("/api/poem/regenerate", response_model=PoemResponse)
async def regenerate_poem_endpoint(payload: RegenerateRequest):
    parent = db.get_latest_poem(payload.parent_poem_id)
    if not parent:
        raise HTTPException(status_code=404, detail="Parent poem not found.")

    try:
        result = await generate_poem(
            character=parent["character"],
            poem_type=parent["poem_type"],
            figures_of_speech=parent["figures_of_speech"],
            rhyme_scheme=parent["rhyme_scheme"],
            tone=parent["tone"],
            nonce=parent["version"],
            feedback=payload.feedback,
        )
    except httpx.HTTPStatusError as exc:
        code = 429 if exc.response.status_code == 429 else 502
        raise HTTPException(status_code=code, detail=f"Upstream LLM error ({exc.response.status_code}).")
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Upstream LLM request timed out or failed.")

    updated = db.add_version(
        poem_id=parent["poem_id"],
        title=result["title"],
        poem=result["poem"],
        figures_used=result["figures_used"],
        warnings=result["warnings"],
        source=result["source"],
        feedback=payload.feedback,
    )
    return updated


@app.patch("/api/poem/{poem_id}", response_model=PoemResponse)
def edit_poem_endpoint(poem_id: str, payload: EditPoemRequest):
    parent = db.get_latest_poem(poem_id)
    if not parent:
        raise HTTPException(status_code=404, detail="Poem not found.")

    updated = db.add_version(
        poem_id=poem_id,
        title=payload.title.strip(),
        poem=payload.poem.strip(),
        figures_used=parent["figures_used"],
        warnings=["Saved manual edit as a new version."],
        source="user-edit",
    )
    return updated


@app.post("/api/poem/export/pdf")
def export_poem_pdf(payload: ExportPdfRequest):
    pdf_bytes = build_poem_pdf(
        title=payload.title,
        poem=payload.poem,
        character=payload.character,
        poem_type=payload.poem_type,
        rhyme_scheme=payload.rhyme_scheme,
        figures_of_speech=payload.figures_of_speech,
        tone=payload.tone,
        version=payload.version,
    )
    safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in payload.title)[:40] or "poem"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}_v{payload.version}.pdf"'},
    )
