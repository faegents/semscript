"""Phase 5: Fidelity evaluation — semantic similarity scoring."""

from __future__ import annotations

import json
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

FIDELITY_THRESHOLD = 85
FIDELITY_TARGET = 95

# ── Scoring system prompt ────────────────────────────────────────────────

_SYSTEM = """\
You are a semantic similarity judge.  You will receive two prompts — an
ORIGINAL and a RECONSTRUCTED version.  Score how well the reconstructed
prompt preserves the meaning, intent, constraints, and desired output
format of the original on a scale from 0 to 100.

Output ONLY a JSON object: {"score": <int>, "rationale": "<brief explanation>"}
"""


def _call_scorer(original: str, reconstructed: str) -> dict:
    """Use GPT-4o-mini to score fidelity between two prompts."""
    import openai

    client = openai.OpenAI()
    user_msg = (
        f"ORIGINAL:\n{original}\n\nRECONSTRUCTED:\n{reconstructed}"
    )
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=256,
        messages=[
            {"role": "system", "content": _SYSTEM},
            {"role": "user", "content": user_msg},
        ],
    )
    raw = resp.choices[0].message.content or "{}"
    text = raw.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
    if text.endswith("```"):
        text = text.rsplit("```", 1)[0]
    return json.loads(text.strip())


def score_fidelity(original: str, reconstructed: str) -> float:
    """Return a 0–100 fidelity score comparing two prompt variants."""
    result = _call_scorer(original, reconstructed)
    return float(result.get("score", 0))


def evaluate_batch(
    pairs: list[tuple[str, str]],
) -> dict:
    """Score a batch of (original, reconstructed) pairs.

    Returns a report dict with per-pair scores, average, and flagged items.
    """
    results = []
    for original, reconstructed in pairs:
        data = _call_scorer(original, reconstructed)
        score = float(data.get("score", 0))
        results.append(
            {
                "original": original[:120],
                "reconstructed": reconstructed[:120],
                "score": score,
                "rationale": data.get("rationale", ""),
                "flagged": score < FIDELITY_THRESHOLD,
            }
        )

    scores = [r["score"] for r in results]
    report = {
        "count": len(results),
        "average_score": round(sum(scores) / len(scores), 2) if scores else 0,
        "target": FIDELITY_TARGET,
        "threshold": FIDELITY_THRESHOLD,
        "meets_target": (sum(scores) / len(scores) >= FIDELITY_TARGET) if scores else False,
        "flagged_count": sum(1 for r in results if r["flagged"]),
        "results": results,
    }

    report_path = REPORTS_DIR / "fidelity_report.json"
    report_path.write_text(json.dumps(report, indent=2))
    return report
