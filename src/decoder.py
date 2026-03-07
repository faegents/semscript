"""Phase 4: Deterministic decoder — Jinja2 templates, no LLM required."""

from __future__ import annotations

import json
from pathlib import Path

from jinja2 import Template

from .schema import SemanticSchema

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "decoded"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# ── Jinja2 reconstruction template ───────────────────────────────────────

_TEMPLATE_SRC = """\
{{ intent }}.
{%- if context %}
Context: {{ context }}.
{%- endif %}
{%- if constraints %}
Requirements:
{%- for c in constraints %}
- {{ c }}
{%- endfor %}
{%- endif %}
{%- if output_format %}
Output format: {{ output_format }}.
{%- endif %}
{%- if examples %}
Examples:
{%- for ex in examples %}
- {{ ex }}
{%- endfor %}
{%- endif %}
{%- if priority and priority != "medium" %}
Priority: {{ priority }}.
{%- endif %}
"""

_TEMPLATE = Template(_TEMPLATE_SRC.strip())


def decode(schema: SemanticSchema) -> str:
    """Reconstruct a clean natural-language prompt from a SemanticSchema."""
    rendered = _TEMPLATE.render(
        intent=schema.intent,
        context=schema.context,
        constraints=schema.constraints,
        output_format=schema.output_format,
        examples=schema.examples,
        priority=schema.priority.value,
    )
    return rendered.strip()


def decode_and_save(schema: SemanticSchema, label: str = "prompt") -> Path:
    """Decode and persist the result to disk."""
    text = decode(schema)
    slug = label[:60].replace(" ", "_").replace("/", "_")
    path = DATA_DIR / f"{slug}.txt"
    path.write_text(text)
    return path
