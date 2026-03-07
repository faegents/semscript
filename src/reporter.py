"""Phase 7: Savings reporter — token-count comparison and cost projection."""

from __future__ import annotations

import json
from pathlib import Path

import tiktoken

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def count_tokens(text: str, model: str = "gpt-4o") -> int:
    """Count tokens using tiktoken."""
    enc = tiktoken.encoding_for_model(model)
    return len(enc.encode(text))


def stage_report(
    original: str,
    compressed: str,
    decoded: str,
) -> dict:
    """Token counts for a single prompt through all stages."""
    tok_orig = count_tokens(original)
    tok_comp = count_tokens(compressed)
    tok_dec = count_tokens(decoded)
    savings_pct = round((1 - tok_dec / tok_orig) * 100, 1) if tok_orig else 0.0
    return {
        "original_tokens": tok_orig,
        "compressed_tokens": tok_comp,
        "decoded_tokens": tok_dec,
        "token_reduction_pct": savings_pct,
    }


def aggregate_report(stages: list[dict]) -> dict:
    """Aggregate per-prompt stats and project savings at scale."""
    if not stages:
        return {}

    avg_orig = sum(s["original_tokens"] for s in stages) / len(stages)
    avg_dec = sum(s["decoded_tokens"] for s in stages) / len(stages)
    avg_savings = round((1 - avg_dec / avg_orig) * 100, 1) if avg_orig else 0.0

    projections = {}
    for volume_label, volume in [
        ("1M", 1_000_000),
        ("10M", 10_000_000),
        ("100M", 100_000_000),
    ]:
        saved = int(volume * (avg_savings / 100))
        projections[volume_label] = {
            "input_tokens": volume,
            "tokens_saved": saved,
            "tokens_after": volume - saved,
        }

    return {
        "prompt_count": len(stages),
        "avg_original_tokens": round(avg_orig, 1),
        "avg_decoded_tokens": round(avg_dec, 1),
        "avg_token_reduction_pct": avg_savings,
        "projections": projections,
        "per_prompt": stages,
    }


def write_savings_report(stages: list[dict]) -> Path:
    """Generate /reports/savings_report.md from aggregated stats."""
    agg = aggregate_report(stages)

    lines = [
        "# SendSpeak Savings Report",
        "",
        f"**Prompts evaluated:** {agg['prompt_count']}",
        f"**Avg original tokens:** {agg['avg_original_tokens']}",
        f"**Avg decoded tokens:** {agg['avg_decoded_tokens']}",
        f"**Avg token reduction:** {agg['avg_token_reduction_pct']}%",
        "",
        "## Projections",
        "",
        "| Monthly Volume | Tokens Saved | Tokens After |",
        "|---------------|-------------|-------------|",
    ]
    for label, proj in agg["projections"].items():
        lines.append(
            f"| {label} | {proj['tokens_saved']:,} | {proj['tokens_after']:,} |"
        )

    lines += [
        "",
        "## Per-Prompt Breakdown",
        "",
        "| # | Original | Decoded | Reduction |",
        "|---|----------|---------|-----------|",
    ]
    for idx, s in enumerate(agg["per_prompt"], 1):
        lines.append(
            f"| {idx} | {s['original_tokens']} | {s['decoded_tokens']} | {s['token_reduction_pct']}% |"
        )

    path = REPORTS_DIR / "savings_report.md"
    path.write_text("\n".join(lines) + "\n")

    # Also dump JSON for programmatic use
    json_path = REPORTS_DIR / "savings_report.json"
    json_path.write_text(json.dumps(agg, indent=2))

    return path
