from __future__ import annotations

import asyncio
from dataclasses import dataclass
import json
import os
import re
from typing import Any
from urllib import error, request


@dataclass
class PoemGenerationResult:
    title: str
    poem: str
    stanzas: int
    word_count: int
    engine: str
    fallback: bool
    notice: str | None = None

    def __getitem__(self, key: str) -> Any:
        return getattr(self, key)

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


class LLMError(Exception):
    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.message = message


def _clean_env(name: str, default: str = "") -> str:
    raw = os.getenv(name, default) or ""
    return raw.strip().strip('"').strip("'")


def _count_stanzas_and_words(text: str) -> tuple[int, int]:
    cleaned = text.strip()
    if not cleaned:
        return 0, 0
    stanzas = [block.strip() for block in re.split(r"\n\s*\n", cleaned) if block.strip()]
    words = re.findall(r"\b[\w'-]+\b", cleaned)
    return len(stanzas), len(words)


def _extract_subject(character: str) -> str:
    stop_words = {
        "a",
        "an",
        "the",
        "of",
        "in",
        "on",
        "at",
        "for",
        "to",
        "with",
        "by",
        "from",
    }
    tokens = [
        tok
        for tok in re.sub(r"[^A-Za-z0-9\s'-]", " ", character or "").split()
        if tok.lower() not in stop_words
    ]
    if not tokens:
        return "Quiet Horizon"
    return " ".join(tokens[:3]).title()


def _build_mock_poem(
    *,
    character: str,
    poem_type: str,
    figures_of_speech: list[str] | None = None,
    rhyme_scheme: str = "Free Form",
    tone: str = "reflective",
    feedback: str | None = None,
    nonce: str | int | None = None,
) -> tuple[str, str]:
    subject = _extract_subject(character)
    tone_clean = (tone or "reflective").strip().lower()
    title = f"Whispers of {subject}"

    poem_type_lower = (poem_type or "").lower()
    if "haiku" in poem_type_lower:
        poem = "\n".join(
            [
                f"Soft {tone_clean} rain falls,",
                f"{subject} pauses in dusk,",
                "Shadows breathe like silk.",
            ]
        )
    elif "limerick" in poem_type_lower:
        poem = (
            f"A bold little tale of {subject},\n"
            f"Kept {tone_clean} through the storm and the hush.\n"
            "With a spark in the lane,\n"
            "It danced through the rain,\n"
            "And ended with a cheerful, warm rush."
        )
    else:
        stanza_1 = (
            f"Along the edge of {tone_clean} light,\n"
            f"{subject} stands like a lantern in mist,\n"
            "Each passing hour is a quiet tide,\n"
            "Tracing what memory keeps."
        )
        stanza_2 = (
            "Glass rain taps a steady measure,\n"
            "Turning the street into silver ink,\n"
            "Until the final line settles\n"
            "Where patience learns to rest."
        )
        poem = f"{stanza_1}\n\n{stanza_2}"

    if feedback and feedback.strip():
        poem = f"{poem}\n\n(Refined for: {feedback.strip()})"

    _ = (figures_of_speech, rhyme_scheme, nonce)
    return title, poem


def _call_chat_completions_sync(
    *,
    api_key: str,
    base_url: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    timeout_seconds: float = 30.0,
) -> tuple[str, str]:
    endpoint = f"{base_url.rstrip('/')}/chat/completions"
    payload = {
        "model": model,
        "temperature": 0.7,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    body = json.dumps(payload).encode("utf-8")
    req = request.Request(
        endpoint,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
    )

    try:
        with request.urlopen(req, timeout=timeout_seconds) as resp:
            raw = resp.read().decode("utf-8")
    except error.HTTPError as exc:
        detail = ""
        try:
            detail = exc.read().decode("utf-8", errors="replace")
        except Exception:
            detail = exc.reason or ""
        raise LLMError(exc.code, f"Upstream LLM error ({exc.code}): {detail[:300]}") from exc
    except Exception as exc:
        raise LLMError(503, f"Upstream LLM request failed: {exc}") from exc

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise LLMError(502, "Upstream LLM returned invalid JSON.") from exc

    if not isinstance(data, dict):
        raise LLMError(502, "Upstream LLM returned unexpected payload type.")

    choices = data.get("choices") or []
    if not choices or not isinstance(choices[0], dict):
        raise LLMError(502, "Upstream LLM returned no choices.")

    message = choices[0].get("message") or {}
    content = message.get("content")
    if isinstance(content, list):
        content = "".join(
            part.get("text", "") if isinstance(part, dict) else str(part)
            for part in content
        )
    content = (content or "").strip()
    if not content:
        raise LLMError(502, "Upstream LLM returned an empty response.")

    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", content, flags=re.I | re.S).strip()
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict) and parsed.get("poem"):
            title = str(parsed.get("title") or "Untitled Poem").strip()
            poem = str(parsed["poem"]).strip()
            return title, poem
    except json.JSONDecodeError:
        pass

    lines = [line.strip() for line in cleaned.splitlines()]
    non_empty = [line for line in lines if line]
    if not non_empty:
        raise LLMError(502, "Upstream LLM response had no poem text.")
    title = (
        re.sub(r"^#+\s*|\*\*|Title:\s*", "", non_empty[0], flags=re.I).strip()
        or "Untitled Poem"
    )
    poem = "\n".join(lines[1:]).strip() if len(lines) > 1 else non_empty[0]
    return title, poem



async def generate_poem(
    *,
    character: str,
    poem_type: str,
    figures_of_speech: list[str] | None = None,
    rhyme_scheme: str = "Free Form",
    tone: str = "reflective",
    feedback: str | None = None,
    existing_poem: str | None = None,
    nonce: str | int | None = None,
) -> PoemGenerationResult:
    api_key = _clean_env("OPENAI_API_KEY")
    base_url = _clean_env("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model = _clean_env("OPENAI_MODEL", "gpt-4o-mini")

    figures_text = ", ".join(figures_of_speech or []) or "none specified"
    system_prompt = (
        "You are VerseCraft, a precise poetry generator. "
        "Return strict JSON with keys 'title' and 'poem' (no markdown fences)."
    )
    user_prompt = (
        f"Character/Persona: {character}\n"
        f"Poem Type: {poem_type}\n"
        f"Figures of Speech: {figures_text}\n"
        f"Rhyme Scheme: {rhyme_scheme}\n"
        f"Tone: {tone}\n"
        f"Feedback: {feedback or 'none'}\n"
        f"Existing Draft: {existing_poem or 'none'}\n"
        f"Regeneration Nonce: {nonce if nonce is not None else 'none'}"
    )

    if api_key:
        try:
            title, poem = await asyncio.to_thread(
                _call_chat_completions_sync,
                api_key=api_key,
                base_url=base_url,
                model=model,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
            )
            stanzas, words = _count_stanzas_and_words(poem)
            return PoemGenerationResult(
                title=title,
                poem=poem,
                stanzas=stanzas,
                word_count=words,
                engine=model,
                fallback=False,
                notice=None,
            )
        except LLMError as exc:
            if exc.status_code not in (401, 403, 404, 429, 500, 502, 503, 504):
                raise
            fallback_notice = (
                f"Generated in offline demo mode ({exc.status_code} fallback); "
                "verify API key, base URL, and credits for live LLM output."
            )
    else:
        fallback_notice = (
            "Generated in offline demo mode; add OPENAI_API_KEY for strict syllable tuning."
        )

    title, poem = _build_mock_poem(
        character=character,
        poem_type=poem_type,
        figures_of_speech=figures_of_speech,
        rhyme_scheme=rhyme_scheme,
        tone=tone,
        feedback=feedback,
        nonce=nonce,
    )
    stanzas, words = _count_stanzas_and_words(poem)
    return PoemGenerationResult(
        title=title,
        poem=poem,
        stanzas=stanzas,
        word_count=words,
        engine="mock-demo-engine",
        fallback=True,
        notice=fallback_notice,
    )
