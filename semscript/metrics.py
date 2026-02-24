"""
metrics.py — Compression ratio and token-count utilities.

Uses tiktoken if available, falls back to whitespace splitting.
"""

from __future__ import annotations


def _tokenize(text: str) -> list[str]:
    """
    Tokenize text for counting purposes.

    Prefers tiktoken (cl100k_base encoding) for accurate sub-word token
    counts; falls back to simple whitespace split.
    """
    try:
        import tiktoken  # noqa: PLC0415

        enc = tiktoken.get_encoding("cl100k_base")
        return enc.encode(text)
    except ImportError:
        pass
    return text.split()


def token_ratio(original: str, compressed: str) -> float:
    """
    Compute the compression ratio as compressed_tokens / original_tokens.

    A ratio < 1.0 indicates compression; lower is better.

    Parameters
    ----------
    original:
        The source English text.
    compressed:
        The SemScript-encoded text.

    Returns
    -------
    float
        Ratio of compressed token count to original token count.
        Returns 0.0 if original is empty.
    """
    orig_tokens = _tokenize(original)
    comp_tokens = _tokenize(compressed)
    if not orig_tokens:
        return 0.0
    return len(comp_tokens) / len(orig_tokens)


def compression_stats(original: str, compressed: str) -> dict:
    """
    Return a dictionary of compression statistics.

    Keys
    ----
    original_tokens : int
    compressed_tokens : int
    token_ratio : float      (compressed / original; lower = more compressed)
    char_ratio : float       (compressed chars / original chars)
    savings_pct : float      (percentage token reduction)

    Parameters
    ----------
    original:
        Source English text.
    compressed:
        SemScript-encoded text.

    Returns
    -------
    dict
    """
    orig_tokens = _tokenize(original)
    comp_tokens = _tokenize(compressed)

    orig_count = len(orig_tokens)
    comp_count = len(comp_tokens)

    t_ratio = (comp_count / orig_count) if orig_count else 0.0
    c_ratio = (len(compressed) / len(original)) if original else 0.0
    savings = (1.0 - t_ratio) * 100.0 if orig_count else 0.0

    return {
        "original_tokens": orig_count,
        "compressed_tokens": comp_count,
        "token_ratio": round(t_ratio, 4),
        "char_ratio": round(c_ratio, 4),
        "savings_pct": round(savings, 2),
    }
