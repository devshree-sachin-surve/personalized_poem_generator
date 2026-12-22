import json
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.config import DB_PATH


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS poems (
                poem_id TEXT PRIMARY KEY,
                character TEXT NOT NULL,
                poem_type TEXT NOT NULL,
                figures_of_speech TEXT NOT NULL,
                rhyme_scheme TEXT NOT NULL,
                tone TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS poem_versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                poem_id TEXT NOT NULL,
                version INTEGER NOT NULL,
                title TEXT NOT NULL,
                poem TEXT NOT NULL,
                figures_used TEXT NOT NULL,
                warnings TEXT NOT NULL,
                source TEXT NOT NULL,
                feedback TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                FOREIGN KEY (poem_id) REFERENCES poems(poem_id)
            )
            """
        )


def _format_record(meta: sqlite3.Row, ver: sqlite3.Row) -> Dict[str, Any]:
    poem_text = ver["poem"]
    stanzas = len([s for s in poem_text.strip().split("\n\n") if s.strip()])
    word_count = len(poem_text.split())
    return {
        "poem_id": meta["poem_id"],
        "version": ver["version"],
        "title": ver["title"],
        "poem": poem_text,
        "stanzas": stanzas,
        "word_count": word_count,
        "character": meta["character"],
        "poem_type": meta["poem_type"],
        "figures_of_speech": json.loads(meta["figures_of_speech"]),
        "rhyme_scheme": meta["rhyme_scheme"],
        "tone": meta["tone"],
        "figures_used": json.loads(ver["figures_used"]),
        "warnings": json.loads(ver["warnings"]),
        "source": ver["source"],
        "created_at": ver["created_at"],
    }


def create_poem(
    character: str,
    poem_type: str,
    figures_of_speech: List[str],
    rhyme_scheme: str,
    tone: str,
    title: str,
    poem: str,
    figures_used: List[str],
    warnings: List[str],
    source: str,
) -> Dict[str, Any]:
    poem_id = f"pm_{uuid.uuid4().hex[:8]}"
    now = datetime.now(timezone.utc).isoformat()
    with _conn() as conn:
        conn.execute(
            """
            INSERT INTO poems (poem_id, character, poem_type, figures_of_speech, rhyme_scheme, tone, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (poem_id, character, poem_type, json.dumps(figures_of_speech), rhyme_scheme, tone, now),
        )
        conn.execute(
            """
            INSERT INTO poem_versions (poem_id, version, title, poem, figures_used, warnings, source, feedback, created_at)
            VALUES (?, 1, ?, ?, ?, ?, ?, '', ?)
            """,
            (poem_id, title, poem, json.dumps(figures_used), json.dumps(warnings), source, now),
        )
        meta = conn.execute("SELECT * FROM poems WHERE poem_id = ?", (poem_id,)).fetchone()
        ver = conn.execute(
            "SELECT * FROM poem_versions WHERE poem_id = ? AND version = 1", (poem_id,)
        ).fetchone()
    return _format_record(meta, ver)


def add_version(
    poem_id: str,
    title: str,
    poem: str,
    figures_used: List[str],
    warnings: List[str],
    source: str,
    feedback: str = "",
) -> Optional[Dict[str, Any]]:
    now = datetime.now(timezone.utc).isoformat()
    with _conn() as conn:
        meta = conn.execute("SELECT * FROM poems WHERE poem_id = ?", (poem_id,)).fetchone()
        if not meta:
            return None
        row = conn.execute(
            "SELECT MAX(version) AS max_v FROM poem_versions WHERE poem_id = ?", (poem_id,)
        ).fetchone()
        next_version = (row["max_v"] or 0) + 1
        conn.execute(
            """
            INSERT INTO poem_versions (poem_id, version, title, poem, figures_used, warnings, source, feedback, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (poem_id, next_version, title, poem, json.dumps(figures_used), json.dumps(warnings), source, feedback, now),
        )
        ver = conn.execute(
            "SELECT * FROM poem_versions WHERE poem_id = ? AND version = ?",
            (poem_id, next_version),
        ).fetchone()
    return _format_record(meta, ver)


def get_latest_poem(poem_id: str) -> Optional[Dict[str, Any]]:
    with _conn() as conn:
        meta = conn.execute("SELECT * FROM poems WHERE poem_id = ?", (poem_id,)).fetchone()
        if not meta:
            return None
        ver = conn.execute(
            "SELECT * FROM poem_versions WHERE poem_id = ? ORDER BY version DESC LIMIT 1",
            (poem_id,),
        ).fetchone()
    return _format_record(meta, ver) if ver else None


def list_poem_versions(poem_id: str) -> List[Dict[str, Any]]:
    with _conn() as conn:
        meta = conn.execute("SELECT * FROM poems WHERE poem_id = ?", (poem_id,)).fetchone()
        if not meta:
            return []
        vers = conn.execute(
            "SELECT * FROM poem_versions WHERE poem_id = ? ORDER BY version DESC",
            (poem_id,),
        ).fetchall()
    return [_format_record(meta, v) for v in vers]


def list_recent_poems(limit: int = 10) -> List[Dict[str, Any]]:
    with _conn() as conn:
        metas = conn.execute(
            "SELECT * FROM poems ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        results = []
        for m in metas:
            v = conn.execute(
                "SELECT * FROM poem_versions WHERE poem_id = ? ORDER BY version DESC LIMIT 1",
                (m["poem_id"],),
            ).fetchone()
            if v:
                results.append(_format_record(m, v))
    return results
