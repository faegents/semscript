"""Tests for the savings reporter."""

from __future__ import annotations

from src.reporter import aggregate_report, count_tokens, stage_report


def test_count_tokens_nonempty() -> None:
    n = count_tokens("Hello world, this is a test.")
    assert n > 0


def test_stage_report_structure() -> None:
    r = stage_report("original prompt text", '{"i":"compressed"}', "decoded prompt text")
    assert "original_tokens" in r
    assert "compressed_tokens" in r
    assert "decoded_tokens" in r
    assert "token_reduction_pct" in r


def test_aggregate_report() -> None:
    stages = [
        {"original_tokens": 100, "compressed_tokens": 30, "decoded_tokens": 70, "token_reduction_pct": 30.0},
        {"original_tokens": 200, "compressed_tokens": 60, "decoded_tokens": 140, "token_reduction_pct": 30.0},
    ]
    agg = aggregate_report(stages)
    assert agg["prompt_count"] == 2
    assert "projections" in agg
    assert "1M" in agg["projections"]
