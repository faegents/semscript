"""
test_encoder.py — Unit tests for the semscript encoder, decoder, and metrics.
"""

from __future__ import annotations

import pytest

from semscript.encoder import encode
from semscript.decoder import decode
from semscript.metrics import token_ratio, compression_stats


# ---------------------------------------------------------------------------
# Encoder tests
# ---------------------------------------------------------------------------

class TestEncoder:
    def test_entity_tagging_org(self):
        result = encode("Stanford University found a new method.")
        assert "ORG=" in result or "Stanford" in result

    def test_entity_tagging_person(self):
        result = encode("Dr. Smith published the results.")
        # Person entity or name should appear
        assert "Smith" in result

    def test_causal_operator(self):
        result = encode("Stress causes inflammation because cortisol rises.")
        assert ":" in result

    def test_contrast_operator(self):
        result = encode("Exercise is beneficial but overtraining causes injury.")
        assert "~" in result

    def test_decrease_operator(self):
        result = encode("The drug reduces inflammation significantly.")
        assert "↓" in result

    def test_increase_operator(self):
        result = encode("The hormone increases cell growth.")
        assert "↑" in result

    def test_article_stripping(self):
        result = encode("A new compound reduces the inflammation in the patients.")
        # Articles stripped — result should be shorter than original
        assert len(result) < len("A new compound reduces the inflammation in the patients.")

    def test_output_is_string(self):
        result = encode("The researchers found interesting results.")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_compression_shorter(self):
        original = (
            "Scientists at Stanford University discovered that a new compound "
            "effectively reduces inflammation in patients with rheumatoid arthritis."
        )
        result = encode(original)
        assert len(result) < len(original)

    def test_temporal_past(self):
        result = encode("The experiment was conducted last year.")
        assert "[T-1]" in result

    def test_temporal_future(self):
        result = encode("The project will be completed next month.")
        assert "[T+1]" in result

    def test_empty_string(self):
        result = encode("")
        assert isinstance(result, str)

    def test_smoke_sentence(self):
        """Primary smoke test sentence from the spec."""
        text = (
            "The researchers discovered that exercise reduces inflammation "
            "in elderly patients."
        )
        result = encode(text)
        # Should contain compression indicators
        assert len(result) < len(text)
        assert isinstance(result, str)


# ---------------------------------------------------------------------------
# Decoder tests
# ---------------------------------------------------------------------------

class TestDecoder:
    def test_arrow_operator(self):
        result = decode("subj→verb→obj")
        assert "leads to" in result

    def test_causal_operator(self):
        result = decode("A: B")
        assert "because" in result

    def test_contrast_operator(self):
        result = decode("A~B")
        assert "but" in result

    def test_decrease_operator(self):
        result = decode("inflam↓")
        assert "decreases" in result

    def test_increase_operator(self):
        result = decode("temp↑")
        assert "increases" in result

    def test_entity_tag_expansion(self):
        result = decode("ORG=Stanford.sci→discovery")
        assert "Stanford" in result
        assert "sci" in result or "Stanford sci" in result

    def test_temporal_past(self):
        result = decode("[T-1] event→outcome")
        assert "Previously" in result or "previously" in result

    def test_temporal_future(self):
        result = decode("[T+1] plan→launch")
        assert "future" in result.lower() or "In the future" in result

    def test_context_bracket(self):
        result = decode("inflam↓[RA.pts]")
        assert "in" in result.lower()

    def test_output_capitalised(self):
        result = decode("simple→test")
        assert result[0].isupper()

    def test_output_ends_with_period(self):
        result = decode("a→b")
        assert result.endswith(".")


# ---------------------------------------------------------------------------
# Metrics tests
# ---------------------------------------------------------------------------

class TestMetrics:
    def test_token_ratio_compressed(self):
        orig = "The quick brown fox jumps over the lazy dog near the river bank"
        comp = "fox→jump[lazy.dog; river]"
        ratio = token_ratio(orig, comp)
        assert ratio < 1.0, "Compressed text should have lower token ratio"

    def test_token_ratio_same(self):
        text = "hello world"
        ratio = token_ratio(text, text)
        assert ratio == pytest.approx(1.0, rel=0.01)

    def test_token_ratio_empty_original(self):
        ratio = token_ratio("", "something")
        assert ratio == 0.0

    def test_compression_stats_keys(self):
        stats = compression_stats("Hello world this is a test", "hello.world.test")
        expected_keys = {
            "original_tokens", "compressed_tokens",
            "token_ratio", "char_ratio", "savings_pct",
        }
        assert expected_keys == set(stats.keys())

    def test_compression_stats_values_type(self):
        stats = compression_stats("Some original text here", "orig.text")
        assert isinstance(stats["original_tokens"], int)
        assert isinstance(stats["compressed_tokens"], int)
        assert isinstance(stats["token_ratio"], float)
        assert isinstance(stats["char_ratio"], float)
        assert isinstance(stats["savings_pct"], float)

    def test_savings_pct_positive(self):
        orig = "This is a longer sentence with many words for testing purposes"
        comp = "long.sent→test"
        stats = compression_stats(orig, comp)
        assert stats["savings_pct"] > 0


# ---------------------------------------------------------------------------
# Round-trip smoke tests
# ---------------------------------------------------------------------------

class TestRoundTrip:
    """Loose round-trip tests: encode then decode, check key terms survive."""

    STOPWORDS = {
        "a", "an", "the", "is", "are", "was", "were", "to", "of",
        "in", "on", "at", "by", "for", "with", "that", "and", "or",
    }

    def _key_terms(self, text: str) -> set[str]:
        return {
            w.lower().strip(".,;:!?")
            for w in text.split()
            if len(w) > 4 and w.lower() not in self.STOPWORDS
        }

    def test_roundtrip_basic(self):
        text = "Exercise reduces inflammation in elderly patients."
        encoded = encode(text)
        decoded = decode(encoded)
        orig_terms = self._key_terms(text)
        decoded_terms = self._key_terms(decoded)
        # At least some key terms should survive the round trip
        overlap = orig_terms & decoded_terms
        assert len(overlap) >= 1, (
            f"No key terms survived round-trip.\n"
            f"Original: {text}\nEncoded: {encoded}\nDecoded: {decoded}"
        )

    def test_roundtrip_causal(self):
        text = "Stress causes cortisol to increase which reduces immune function."
        encoded = encode(text)
        assert isinstance(encoded, str)
        decoded = decode(encoded)
        assert isinstance(decoded, str)
        assert len(decoded) > 0
