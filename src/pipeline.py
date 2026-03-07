"""Phase 6: End-to-end pipeline with CLI interface."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from .compressor import compress, decompress
from .decoder import decode
from .evaluator import evaluate_batch, score_fidelity
from .extractor import extract
from .reporter import count_tokens, stage_report, write_savings_report
from .schema import TEST_PROMPTS

LOGS_DIR = Path(__file__).resolve().parent.parent / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)


def _log_tokens(entry: dict) -> None:
    """Append a token-usage entry to the JSONL log."""
    path = LOGS_DIR / "token_usage.jsonl"
    with path.open("a") as f:
        f.write(json.dumps(entry) + "\n")


def run_single(
    prompt: str,
    *,
    backend: str = "anthropic",
    upstream_api: str = "openai",
    evaluate: bool = False,
) -> dict:
    """Run the full pipeline on a single prompt.

    Returns a dict with schema, compressed, decoded, tokens, and optional fidelity.
    """
    t0 = time.perf_counter()

    # 1. Extract
    schema = extract(prompt, backend=backend, save=True)

    # 2. Compress
    compressed = compress(schema)

    # 3. Decompress (verify round-trip)
    recovered = decompress(compressed)

    # 4. Decode
    decoded = decode(recovered)

    # 5. Token counts
    tokens = stage_report(prompt, compressed, decoded)
    elapsed = round(time.perf_counter() - t0, 3)

    result = {
        "original_prompt": prompt,
        "schema": schema.model_dump(),
        "compressed": compressed,
        "decoded": decoded,
        "tokens": tokens,
        "elapsed_seconds": elapsed,
    }

    # 6. Optional fidelity scoring
    if evaluate:
        fidelity = score_fidelity(prompt, decoded)
        result["fidelity"] = fidelity

    _log_tokens({**tokens, "elapsed": elapsed})
    return result


def run_batch(
    prompts: list[str] | None = None,
    *,
    backend: str = "anthropic",
    evaluate: bool = False,
) -> dict:
    """Run the pipeline on a batch of prompts (defaults to TEST_PROMPTS)."""
    prompts = prompts or TEST_PROMPTS
    results = []
    stages = []

    for prompt in prompts:
        r = run_single(prompt, backend=backend, evaluate=evaluate)
        results.append(r)
        stages.append(r["tokens"])

    report_path = write_savings_report(stages)

    summary = {
        "count": len(results),
        "savings_report": str(report_path),
        "results": results,
    }

    if evaluate:
        pairs = [(r["original_prompt"], r["decoded"]) for r in results]
        fidelity_report = evaluate_batch(pairs)
        summary["fidelity_report"] = fidelity_report

    return summary


# ── CLI ───────────────────────────────────────────────────────────────────


def main() -> None:
    parser = argparse.ArgumentParser(
        description="SendSpeak prompt compression pipeline",
    )
    parser.add_argument(
        "--prompt",
        type=str,
        default=None,
        help="Single prompt to compress (omit for batch mode with test prompts)",
    )
    parser.add_argument(
        "--api",
        choices=["openai", "anthropic"],
        default="openai",
        help="Upstream API target (default: openai)",
    )
    parser.add_argument(
        "--backend",
        choices=["anthropic", "openai"],
        default="anthropic",
        help="Extraction backend (default: anthropic)",
    )
    parser.add_argument(
        "--evaluate",
        action="store_true",
        help="Run fidelity evaluation after compression",
    )
    parser.add_argument(
        "--batch",
        action="store_true",
        help="Run against all 20 test prompts",
    )

    args = parser.parse_args()

    if args.prompt:
        result = run_single(
            args.prompt,
            backend=args.backend,
            upstream_api=args.api,
            evaluate=args.evaluate,
        )
        print(json.dumps(result, indent=2))
    elif args.batch:
        summary = run_batch(backend=args.backend, evaluate=args.evaluate)
        print(json.dumps(summary, indent=2))
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
