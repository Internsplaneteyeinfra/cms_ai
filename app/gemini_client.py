from __future__ import annotations

import base64
import json
import re
from typing import Any

import httpx

from .config import Settings


class GeminiError(Exception):
    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.status_code = status_code


async def run_gemini(
    settings: Settings,
    *,
    prompt: str,
    images: list[tuple[str, bytes]],
    response_schema: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], str]:
    if not settings.gemini_api_key:
        raise GeminiError("GEMINI_API_KEY is not configured on the server", 500)

    parts: list[dict[str, Any]] = [{"text": prompt}]
    for mime, raw in images:
        parts.append(
            {
                "inline_data": {
                    "mime_type": mime,
                    "data": base64.b64encode(raw).decode("ascii"),
                }
            }
        )

    generation_config: dict[str, Any] = {
        "temperature": 0.2,
        "maxOutputTokens": 8192,
        "responseMimeType": "application/json",
    }
    if response_schema is not None:
        generation_config["responseSchema"] = response_schema

    payload = {
        "contents": [{"parts": parts}],
        "generationConfig": generation_config,
    }

    model = settings.gemini_model.strip()
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent"
    )

    async with httpx.AsyncClient(timeout=settings.request_timeout_sec) as client:
        res = await client.post(url, params={"key": settings.gemini_api_key}, json=payload)

    if res.status_code == 429:
        raise GeminiError("Gemini rate limit — try again shortly", 429)
    if res.status_code >= 400:
        detail = ""
        try:
            detail = res.json().get("error", {}).get("message", "")
        except Exception:
            detail = res.text[:200]
        raise GeminiError(detail or f"Gemini error {res.status_code}", 502)

    data = res.json()
    text = _extract_text(data)
    parsed = _parse_json_text(text)
    return parsed, text


def _extract_text(data: dict[str, Any]) -> str:
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError) as exc:
        raise GeminiError("Gemini returned an empty response", 502) from exc


def _parse_json_text(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.IGNORECASE).strip()
    try:
        obj = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise GeminiError("Analysis JSON was unreadable", 502) from exc
    if not isinstance(obj, dict):
        raise GeminiError("Analysis JSON must be an object", 502)
    return obj