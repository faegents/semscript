"""Phase 2: Intent extraction — small-model powered semantic parser."""

from __future__ import annotations

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import ValidationError

from .schema import SemanticSchema

load_dotenv()

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "extracted"
DATA_DIR.mkdir(parents=True, exist_ok=True)

MAX_RETRIES = 3

# ── Extraction system prompt ──────────────────────────────────────────────

SYSTEM_PROMPT = """\
You are a semantic intent extractor.  Given a user prompt, output ONLY a JSON
object with these exact keys — no markdown fences, no explanation:

{
  "intent": "<primary action or goal>",
  "context": "<background / domain>",
  "constraints": ["<rule 1>", ...],
  "output_format": "<desired response shape>",
  "examples": ["<example 1>", ...],
  "priority": "low" | "medium" | "high" | "critical"
}

Rules:
- intent must be a concise imperative sentence.
- constraints is a list of strings (may be empty).
- examples is a list of strings (may be empty).
- priority defaults to "medium" if unclear.
- Output valid JSON only.
"""


def _call_anthropic(prompt: str) -> str:
    """Call Claude Haiku for extraction."""
    import anthropic

    client = anthropic.Anthropic()
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text


def _call_openai(prompt: str) -> str:
    """Fallback: call a small OpenAI model for extraction."""
    import openai

    client = openai.OpenAI()
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=1024,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    )
    return resp.choices[0].message.content or ""


def _parse_json(raw: str) -> dict:
    """Strip markdown fences and parse JSON."""
    text = raw.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
    if text.endswith("```"):
        text = text.rsplit("```", 1)[0]
    return json.loads(text.strip())


def extract(
    prompt: str,
    *,
    backend: str = "anthropic",
    save: bool = True,
) -> SemanticSchema:
    """Extract semantic intent from *prompt* and return a validated schema.

    Retries up to MAX_RETRIES on malformed output.
    """
    caller = _call_anthropic if backend == "anthropic" else _call_openai
    last_error: Exception | None = None

    for _ in range(MAX_RETRIES):
        raw = caller(prompt)
        try:
            data = _parse_json(raw)
            schema = SemanticSchema(**data)
            if save:
                _save(prompt, schema)
            return schema
        except (json.JSONDecodeError, ValidationError) as exc:
            last_error = exc

    raise RuntimeError(
        f"Failed to extract valid schema after {MAX_RETRIES} retries: {last_error}"
    )


def _save(prompt: str, schema: SemanticSchema) -> Path:
    """Persist extracted schema to disk."""
    slug = prompt[:60].replace(" ", "_").replace("/", "_")
    path = DATA_DIR / f"{slug}.json"
    path.write_text(
        json.dumps(
            {"original_prompt": prompt, "schema": schema.model_dump()},
            indent=2,
        )
    )
    return path
