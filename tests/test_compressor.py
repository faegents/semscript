"""Tests for the compressor — round-trip fidelity and format checks."""

from __future__ import annotations

import json

import pytest

from src.compressor import compress, decompress
from src.schema import Priority, SemanticSchema


# ── Fixtures ──────────────────────────────────────────────────────────────


@pytest.fixture
def full_schema() -> SemanticSchema:
    return SemanticSchema(
        intent="Write a Python function returning top-k elements using min-heap",
        context="Python programming, heap data structure",
        constraints=["Must use min-heap", "Include type hints", "Include docstring"],
        output_format="Python source code",
        examples=["heapq.nsmallest(k, nums)"],
        priority=Priority.HIGH,
    )


@pytest.fixture
def minimal_schema() -> SemanticSchema:
    return SemanticSchema(intent="Say hello")


@pytest.fixture
def empty_lists_schema() -> SemanticSchema:
    return SemanticSchema(
        intent="Summarize text",
        context="NLP task",
        constraints=[],
        output_format="bullet list",
        examples=[],
        priority=Priority.LOW,
    )


# ── Round-trip tests ──────────────────────────────────────────────────────


class TestRoundTrip:
    def test_full_schema_round_trip(self, full_schema: SemanticSchema) -> None:
        blob = compress(full_schema)
        recovered = decompress(blob)
        # Stopwords are stripped, so we compare via compress() idempotence
        assert compress(recovered) == blob

    def test_minimal_schema_round_trip(self, minimal_schema: SemanticSchema) -> None:
        blob = compress(minimal_schema)
        recovered = decompress(blob)
        assert compress(recovered) == blob

    def test_empty_lists_round_trip(self, empty_lists_schema: SemanticSchema) -> None:
        blob = compress(empty_lists_schema)
        recovered = decompress(blob)
        assert compress(recovered) == blob

    def test_all_priorities(self) -> None:
        for pri in Priority:
            s = SemanticSchema(intent="test", priority=pri)
            blob = compress(s)
            r = decompress(blob)
            assert r.priority == pri


# ── Format tests ──────────────────────────────────────────────────────────


class TestFormat:
    def test_output_is_valid_json(self, full_schema: SemanticSchema) -> None:
        blob = compress(full_schema)
        parsed = json.loads(blob)
        assert isinstance(parsed, dict)

    def test_keys_are_single_char(self, full_schema: SemanticSchema) -> None:
        blob = compress(full_schema)
        parsed = json.loads(blob)
        for key in parsed:
            assert len(key) == 1, f"Key '{key}' is not a single character"

    def test_constraints_pipe_delimited(self, full_schema: SemanticSchema) -> None:
        blob = compress(full_schema)
        parsed = json.loads(blob)
        assert "|" in parsed.get("n", "")

    def test_empty_fields_omitted(self, minimal_schema: SemanticSchema) -> None:
        blob = compress(minimal_schema)
        parsed = json.loads(blob)
        # Only intent and priority should be present
        assert "c" not in parsed  # context empty
        assert "n" not in parsed  # constraints empty
        assert "x" not in parsed  # examples empty

    def test_compressed_smaller_than_original(self, full_schema: SemanticSchema) -> None:
        original_json = full_schema.model_dump_json()
        compressed = compress(full_schema)
        assert len(compressed) < len(original_json)


# ── Stopword stripping ───────────────────────────────────────────────────


class TestStopwords:
    def test_stopwords_removed_from_intent(self) -> None:
        s = SemanticSchema(intent="Write a function that is able to parse the data")
        blob = compress(s)
        parsed = json.loads(blob)
        intent = parsed["i"]
        for word in ["a", "that", "is", "to", "the"]:
            assert f" {word} " not in f" {intent} "

    def test_content_words_preserved(self) -> None:
        s = SemanticSchema(intent="Write function parse data")
        blob = compress(s)
        parsed = json.loads(blob)
        assert "Write" in parsed["i"]
        assert "function" in parsed["i"]
        assert "parse" in parsed["i"]
        assert "data" in parsed["i"]
