"""
decoder.py — SemScript compact notation → English text.

Template-based reconstruction. Handles the core operator set.
"""

from __future__ import annotations

import re


# ---------------------------------------------------------------------------
# Operator → English templates
# ---------------------------------------------------------------------------

TEMPORAL_LABELS = {
    "[T-1]": "Previously",
    "[T+1]": "In the future",
    "[T0]": "",
}

ENTITY_TAG_PREFIXES = ("PERSON=", "ORG=", "LOC=", "DATE=", "NUM=")

OPERATOR_PATTERNS = [
    # Arrow operators
    (r"→", " leads to "),
    (r"←", " is caused by "),
    # Scalar
    (r"↑", " increases "),
    (r"↓", " decreases "),
    # Logic / connectives
    (r":", " because "),
    (r"~", " but "),
    (r";", " and "),
    # Approximate / inequality
    (r"≈", " approximately "),
    (r"≠", " is not "),
    (r"\|", " or "),
    # Quantifiers
    (r"∀", "all "),
    (r"∃", "some "),
    (r"¬", "not "),
]


def _expand_entity_tags(text: str) -> str:
    """Convert TAG=Value → Value (drop tag prefix, restore dots as spaces)."""
    # Match TAG=something (dots become spaces)
    pattern = re.compile(
        r"(?:PERSON|ORG|LOC|DATE|NUM)=([A-Za-z0-9._\-]+)"
    )

    def replacer(m: re.Match) -> str:
        value = m.group(1).replace(".", " ")
        return value

    return pattern.sub(replacer, text)


def _expand_context_brackets(text: str) -> str:
    """Convert [context] → (in the context of context)."""
    # Temporal markers handled separately
    text = re.sub(
        r"\[T-1\]", "Previously, ", text
    )
    text = re.sub(
        r"\[T\+1\]", "In the future, ", text
    )
    text = re.sub(
        r"\[T0\]", "", text
    )
    # Generic [ctx]
    text = re.sub(
        r"\[([^\]]+)\]", r" (in \1)", text
    )
    return text


def _expand_metadata(text: str) -> str:
    """Strip {metadata} blocks — not reconstructable."""
    return re.sub(r"\{[^}]*\}", "", text)


def _expand_operators(text: str) -> str:
    for pattern, replacement in OPERATOR_PATTERNS:
        text = re.sub(pattern, replacement, text)
    return text


def _capitalise_sentences(text: str) -> str:
    """Capitalise the first letter of each sentence."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    out = []
    for s in sentences:
        s = s.strip()
        if s:
            out.append(s[0].upper() + s[1:])
    result = " ".join(out)
    if result and result[-1] not in ".!?":
        result += "."
    return result


def _clean_whitespace(text: str) -> str:
    text = re.sub(r"\s{2,}", " ", text)
    text = re.sub(r"\s([,.])", r"\1", text)
    return text.strip()


def _pointer_expand(text: str) -> str:
    """
    Expand pointer variables: e.g. x=compound → remember 'compound',
    later occurrences of 'x' alone → 'compound'.
    Simple single-pass scan.
    """
    pointer_map: dict[str, str] = {}
    # Find definitions like x=word or y=multi.word
    define_pat = re.compile(r"\b([a-z])\s*=\s*([A-Za-z0-9._]+)")
    for m in define_pat.finditer(text):
        pointer_map[m.group(1)] = m.group(2).replace(".", " ")
    # Strip definitions
    text = define_pat.sub(lambda m: m.group(2).replace(".", " "), text)
    # Replace standalone pointer refs
    for ptr, val in pointer_map.items():
        text = re.sub(rf"\b{re.escape(ptr)}\b", val, text)
    return text


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def decode(semscript: str) -> str:
    """
    Reconstruct natural English from a SemScript string.

    Parameters
    ----------
    semscript:
        A SemScript-encoded string.

    Returns
    -------
    str
        Reconstructed English sentence(s).
    """
    text = semscript

    # Order matters: expand pointers first, then strip metadata,
    # then temporal/brackets, then operators, then entity tags.
    text = _pointer_expand(text)
    text = _expand_metadata(text)
    text = _expand_context_brackets(text)
    text = _expand_operators(text)
    text = _expand_entity_tags(text)
    text = _clean_whitespace(text)
    text = _capitalise_sentences(text)

    return text
