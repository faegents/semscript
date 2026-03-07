"""Tests for schema validation and ground truth data."""

from __future__ import annotations

import pytest

from src.schema import GROUND_TRUTH, TEST_PROMPTS, Priority, SemanticSchema


def test_test_prompts_count() -> None:
    assert len(TEST_PROMPTS) == 20


def test_ground_truth_count() -> None:
    assert len(GROUND_TRUTH) == 5


def test_schema_defaults() -> None:
    s = SemanticSchema(intent="test")
    assert s.context == ""
    assert s.constraints == []
    assert s.output_format == ""
    assert s.examples == []
    assert s.priority == Priority.MEDIUM


def test_schema_validation() -> None:
    with pytest.raises(Exception):
        SemanticSchema()  # intent is required


def test_ground_truth_valid() -> None:
    for gt in GROUND_TRUTH:
        assert gt.intent
        assert isinstance(gt.constraints, list)
