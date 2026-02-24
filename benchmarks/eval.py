"""
eval.py — Benchmark evaluation for the semscript encoder.

Metrics:
  - Token compression ratio (encoded / original)
  - Character compression ratio
  - Approximate fidelity check (does decode(encode(x)) contain key terms?)

Run with: semscript benchmark
      or: python benchmarks/eval.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Allow running from project root
sys.path.insert(0, str(Path(__file__).parent.parent))

from benchmarks.corpus.samples import SAMPLES
from semscript.encoder import encode
from semscript.decoder import decode
from semscript.metrics import compression_stats


def _key_term_overlap(original: str, reconstructed: str) -> float:
    """
    Compute fraction of significant words from original present in reconstructed.

    Strips stopwords and short tokens for a rough fidelity estimate.
    """
    STOP = {
        "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
        "have", "has", "had", "do", "does", "did", "will", "would", "shall",
        "should", "may", "might", "must", "can", "could", "to", "of", "in",
        "on", "at", "by", "for", "with", "from", "that", "this", "it", "its",
        "and", "or", "but", "not", "no", "so", "if", "as", "into", "than",
    }
    orig_words = {
        w.lower().strip(".,;:!?()[]{}") 
        for w in original.split() 
        if len(w) > 3 and w.lower() not in STOP
    }
    recon_words = {
        w.lower().strip(".,;:!?()[]{}") 
        for w in reconstructed.split() 
        if len(w) > 3 and w.lower() not in STOP
    }
    if not orig_words:
        return 1.0
    overlap = orig_words & recon_words
    return len(overlap) / len(orig_words)


def run_benchmarks(
    samples: list[tuple[str, str]] | None = None,
    verbose: bool = True,
) -> dict:
    """
    Run encoding benchmarks on the sample corpus.

    Parameters
    ----------
    samples:
        List of (english, reference_semscript) tuples.
        Defaults to the full SAMPLES corpus.
    verbose:
        Print per-sample output.

    Returns
    -------
    dict
        Aggregate statistics.
    """
    if samples is None:
        samples = SAMPLES

    total = len(samples)
    token_ratios = []
    char_ratios = []
    fidelity_scores = []
    errors = []

    if verbose:
        print(f"Running benchmarks on {total} samples...\n")
        print(f"{'#':>3}  {'T-Ratio':>8}  {'C-Ratio':>8}  {'Fidelity':>9}  Sample")
        print("-" * 72)

    for i, (english, _reference_ss) in enumerate(samples, 1):
        try:
            encoded = encode(english)
            stats = compression_stats(english, encoded)
            reconstructed = decode(encoded)
            fidelity = _key_term_overlap(english, reconstructed)

            token_ratios.append(stats["token_ratio"])
            char_ratios.append(stats["char_ratio"])
            fidelity_scores.append(fidelity)

            if verbose:
                snippet = english[:50].replace("\n", " ")
                print(
                    f"{i:>3}  {stats['token_ratio']:>8.3f}  "
                    f"{stats['char_ratio']:>8.3f}  "
                    f"{fidelity:>9.2%}  {snippet}..."
                )
        except Exception as exc:
            errors.append((i, english[:40], str(exc)))
            if verbose:
                print(f"{i:>3}  ERROR: {exc}")

    # Aggregate
    n = len(token_ratios)
    avg_token = sum(token_ratios) / n if n else 0
    avg_char = sum(char_ratios) / n if n else 0
    avg_fidelity = sum(fidelity_scores) / n if n else 0
    best_token = min(token_ratios) if token_ratios else 0
    worst_token = max(token_ratios) if token_ratios else 0

    if verbose:
        print()
        print("=" * 72)
        print("SUMMARY")
        print("=" * 72)
        print(f"  Samples processed : {n}/{total}")
        print(f"  Avg token ratio   : {avg_token:.4f}  (lower = more compressed)")
        print(f"  Avg char ratio    : {avg_char:.4f}")
        print(f"  Best compression  : {best_token:.4f}")
        print(f"  Worst compression : {worst_token:.4f}")
        print(f"  Avg fidelity      : {avg_fidelity:.2%}  (key-term overlap)")
        if errors:
            print(f"\n  Errors ({len(errors)}):")
            for idx, snippet, err in errors:
                print(f"    [{idx}] {snippet!r}: {err}")

    return {
        "total": total,
        "processed": n,
        "avg_token_ratio": round(avg_token, 4),
        "avg_char_ratio": round(avg_char, 4),
        "best_token_ratio": round(best_token, 4),
        "worst_token_ratio": round(worst_token, 4),
        "avg_fidelity": round(avg_fidelity, 4),
        "errors": errors,
    }


def main() -> None:
    results = run_benchmarks(verbose=True)
    sys.exit(0 if not results["errors"] else 1)


if __name__ == "__main__":
    main()
