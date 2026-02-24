"""
semscript — Semantic compression library for English text.

Encodes natural language into SemScript compact notation and decodes it back.
"""

from semscript.encoder import encode
from semscript.decoder import decode
from semscript.metrics import token_ratio, compression_stats

__all__ = ["encode", "decode", "token_ratio", "compression_stats"]
__version__ = "0.1.0"
