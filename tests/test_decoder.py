"""Tests for the Jinja2-based decoder."""

from __future__ import annotations

import pytest

from src.decoder import decode
from src.schema import Priority, SemanticSchema


def test_basic_decode() -> None:
    s = SemanticSchema(
        intent="Write a sorting algorithm",
        context="Computer science",
        constraints=["Use quicksort", "O(n log n) average"],
        output_format="Python code",
        priority=Priority.MEDIUM,
    )
    text = decode(s)
    assert "Write a sorting algorithm" in text
    assert "Computer science" in text
    assert "Use quicksort" in text
    assert "Python code" in text
    # Medium priority is omitted by template
    assert "Priority" not in text


def test_high_priority_included() -> None:
    s = SemanticSchema(intent="Fix critical bug", priority=Priority.CRITICAL)
    text = decode(s)
    assert "critical" in text.lower()


def test_minimal_decode() -> None:
    s = SemanticSchema(intent="Hello world")
    text = decode(s)
    assert text.startswith("Hello world")


def test_examples_rendered() -> None:
    s = SemanticSchema(
        intent="Generate SQL",
        examples=["SELECT * FROM users", "SELECT id FROM orders"],
    )
    text = decode(s)
    assert "SELECT * FROM users" in text
    assert "SELECT id FROM orders" in text
