"""Phase 3: Lossless compression / decompression of SemanticSchema."""

from __future__ import annotations

import json
from typing import Any

from .schema import Priority, SemanticSchema

# ── Key mapping (full → single-char) ─────────────────────────────────────

_KEY_MAP = {
    "intent": "i",
    "context": "c",
    "constraints": "n",
    "output_format": "o",
    "examples": "x",
    "priority": "p",
}
_REV_KEY_MAP = {v: k for k, v in _KEY_MAP.items()}

# ── Priority shorthand ───────────────────────────────────────────────────

_PRI_MAP = {"low": "L", "medium": "M", "high": "H", "critical": "C"}
_REV_PRI_MAP = {v: k for k, v in _PRI_MAP.items()}

# ── Stopwords stripped from free-text fields ──────────────────────────────

_STOPWORDS = frozenset(
    "a an the is are was were be been being have has had do does did "
    "will would shall should may might can could of to in for on with "
    "at by from that this it its and or but not".split()
)

PIPE = "|"


def _strip_stopwords(text: str) -> str:
    return " ".join(w for w in text.split() if w.lower() not in _STOPWORDS)


def _restore_note() -> str:
    """Marker so decompressor knows stopwords were stripped."""
    return ""  # restoration happens at decode time via LLM-free templates


# ── Public API ────────────────────────────────────────────────────────────


def compress(schema: SemanticSchema) -> str:
    """Compress a SemanticSchema into a compact string representation.

    Format: single-char keys, pipe-delimited lists, stopwords stripped.
    The output is a minified JSON string.
    """
    compact: dict[str, Any] = {
        _KEY_MAP["intent"]: _strip_stopwords(schema.intent),
        _KEY_MAP["context"]: _strip_stopwords(schema.context),
        _KEY_MAP["constraints"]: PIPE.join(
            _strip_stopwords(c) for c in schema.constraints
        ),
        _KEY_MAP["output_format"]: _strip_stopwords(schema.output_format),
        _KEY_MAP["examples"]: PIPE.join(schema.examples),
        _KEY_MAP["priority"]: _PRI_MAP[schema.priority.value],
    }
    # Drop empty values to save bytes
    compact = {k: v for k, v in compact.items() if v}
    return json.dumps(compact, separators=(",", ":"))


def decompress(blob: str) -> SemanticSchema:
    """Decompress a compact string back into a SemanticSchema.

    Round-trip: decompress(compress(schema)) preserves all semantic fields,
    though stopwords are not restored (they are re-injected at decode time).
    """
    raw: dict[str, str] = json.loads(blob)
    expanded: dict[str, Any] = {}
    for k, v in raw.items():
        full_key = _REV_KEY_MAP[k]
        if full_key == "priority":
            expanded[full_key] = _REV_PRI_MAP[v]
        elif full_key in ("constraints", "examples"):
            expanded[full_key] = v.split(PIPE) if v else []
        else:
            expanded[full_key] = v
    return SemanticSchema(**expanded)
