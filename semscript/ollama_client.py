"""
ollama_client.py — Integration with semscript-deepseek via Ollama.

Base URL: http://172.18.0.1:11434
Model:    semscript-deepseek
"""

from __future__ import annotations

import json
import urllib.request
import urllib.error
from typing import Optional

BASE_URL = "http://172.18.0.1:11434"
MODEL = "semscript-deepseek"
TIMEOUT = 60  # seconds


def is_available() -> bool:
    """
    Check whether the Ollama server at BASE_URL is reachable.

    Returns
    -------
    bool
        True if the server responds to /api/tags, False otherwise.
    """
    try:
        req = urllib.request.Request(
            f"{BASE_URL}/api/tags",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status == 200
    except Exception:
        return False


def _post(endpoint: str, payload: dict) -> str:
    """POST JSON payload to an Ollama endpoint and return the response text."""
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{BASE_URL}{endpoint}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    response_text = ""
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        raw = resp.read().decode("utf-8")
        # Ollama returns newline-delimited JSON (streaming)
        for line in raw.strip().splitlines():
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
                response_text += obj.get("response", "")
            except json.JSONDecodeError:
                response_text += line
    return response_text.strip()


def validate(semscript: str) -> str:
    """
    Send a SemScript string to semscript-deepseek for verification/correction.

    The model is asked to return only the corrected SemScript, no explanation.

    Parameters
    ----------
    semscript:
        A SemScript-encoded string to validate.

    Returns
    -------
    str
        Corrected SemScript string, or the original if the model is unavailable.
    """
    if not is_available():
        return semscript

    prompt = (
        "You are a SemScript validator. "
        "Review the following SemScript notation and return only the "
        "corrected/improved SemScript. No explanation. No extra text.\n\n"
        f"Input: {semscript}\n\nOutput:"
    )
    try:
        result = _post(
            "/api/generate",
            {"model": MODEL, "prompt": prompt, "stream": True},
        )
        return result if result else semscript
    except Exception:
        return semscript


def compress_via_llm(text: str) -> str:
    """
    Ask semscript-deepseek to directly compress English text to SemScript.

    This is slower than rule-based encoding but may produce higher-quality
    output for complex sentences.

    Parameters
    ----------
    text:
        Source English text.

    Returns
    -------
    str
        SemScript-encoded string from the LLM, or empty string on failure.
    """
    if not is_available():
        raise RuntimeError(
            f"Ollama server not reachable at {BASE_URL}. "
            "Check that Ollama is running."
        )

    prompt = (
        "You are a SemScript encoder. Convert the following English text into "
        "compact SemScript notation using these rules:\n"
        "- Operators: → (leads to) ← (caused by) ↑↓ (increase/decrease) "
        ": (because/therefore) ~ (contrast) ; (and) ≈ (approx) ≠ (not) | (or)\n"
        "- Scoping: [] condition/context {} metadata () arguments\n"
        "- Entity tags: PERSON= ORG= LOC= DATE= NUM=\n"
        "- Quantifiers: ∀ (all) ∃ (some) ¬ (not)\n"
        "- Time: [T-1] past [T+1] future [T0] present\n"
        "- Strip articles (a, an, the) and inferrable prepositions\n"
        "- Use dot notation for compound entities: ORG=Stanford.sci\n\n"
        "Return ONLY the SemScript. No explanation.\n\n"
        f"English: {text}\n\nSemScript:"
    )
    try:
        result = _post(
            "/api/generate",
            {"model": MODEL, "prompt": prompt, "stream": True},
        )
        return result if result else ""
    except Exception as exc:
        raise RuntimeError(f"LLM compression failed: {exc}") from exc
