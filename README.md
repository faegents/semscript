# semscript

**Semantic compression library** — encodes English text into compact SemScript notation and decodes it back.

SemScript reduces natural language by 40–70% in token count while preserving logical structure: entities, causality, contrast, scalar direction, and temporal context.

---

## Quick Example

```python
from semscript import encode, decode, compression_stats

text = (
    "Scientists at Stanford University discovered that a new compound "
    "effectively reduces inflammation in patients with rheumatoid arthritis."
)

encoded = encode(text)
print(encoded)
# → ORG=Stanford.sci→compound.new: inflam↓[RA.pts]

decoded = decode(encoded)
print(decoded)
# → Stanford sci leads to compound new because inflam decreases (in RA pts).

stats = compression_stats(text, encoded)
print(stats)
# → {'original_tokens': 19, 'compressed_tokens': 7, 'token_ratio': 0.368, ...}
```

---

## Installation

### Requirements

- Python 3.10+
- spaCy (with `en_core_web_sm` model)

```bash
pip install spacy
python -m spacy download en_core_web_sm

# Install semscript
pip install -e /path/to/semscript/
```

### Optional: tiktoken for accurate token counting

```bash
pip install tiktoken
```

---

## CLI Usage

```bash
# Compress a text file to SemScript
semscript compress input.txt

# Compress with LLM refinement (requires Ollama)
semscript compress input.txt --ollama

# Decode a SemScript file back to English
semscript decode encoded.txt

# Run benchmark suite
semscript benchmark

# Validate SemScript via LLM
semscript validate encoded.txt
```

---

## Python API

### `encode(text, use_ollama=False) -> str`

Encode English text into SemScript notation.

```python
from semscript import encode

result = encode("The drug reduces inflammation in elderly patients.")
# → "[T-1] drug→inflam↓[elderly.pts]"

# With LLM refinement via Ollama
result = encode(text, use_ollama=True)
```

### `decode(semscript) -> str`

Reconstruct approximate natural English from SemScript.

```python
from semscript import decode

text = decode("ORG=Stanford.sci→compound.new: inflam↓[RA.pts]")
# → "Stanford sci leads to compound new because inflam decreases (in RA pts)."
```

### `token_ratio(original, compressed) -> float`

Compute compression ratio (compressed tokens / original tokens). Lower = better.

```python
from semscript import token_ratio

ratio = token_ratio("The quick brown fox jumps over the lazy dog", "fox→jump[lazy.dog]")
# → 0.333
```

### `compression_stats(original, compressed) -> dict`

Full compression statistics.

```python
from semscript import compression_stats

stats = compression_stats(original_text, encoded_text)
# {
#   'original_tokens': 19,
#   'compressed_tokens': 7,
#   'token_ratio': 0.3684,
#   'char_ratio': 0.4211,
#   'savings_pct': 63.16
# }
```

---

## SemScript Notation Reference

| Symbol | Meaning                    |
|--------|----------------------------|
| `→`    | leads to / implies         |
| `←`    | caused by                  |
| `↑`    | increases                  |
| `↓`    | decreases                  |
| `:`    | because / therefore        |
| `~`    | but / contrast             |
| `;`    | and / also                 |
| `≈`    | approximately              |
| `≠`    | not equal                  |
| `\|`   | or                         |
| `[…]`  | condition / context        |
| `{…}`  | metadata                   |
| `(…)`  | arguments                  |
| `∀`    | all (universal)            |
| `∃`    | some (existential)         |
| `¬`    | not (negation)             |
| `[T-1]`| past tense context         |
| `[T0]` | present / timeless         |
| `[T+1]`| future tense context       |

Entity tags: `PERSON=`, `ORG=`, `LOC=`, `DATE=`, `NUM=`

See [SPEC.md](SPEC.md) for the full grammar reference.

---

## Ollama Integration

`semscript` can use the `semscript-deepseek` model running on a local Ollama
instance to validate and improve encodings.

**Default endpoint:** `http://172.18.0.1:11434`  
**Model:** `semscript-deepseek`

```python
from semscript.ollama_client import is_available, validate, compress_via_llm

if is_available():
    # Validate/correct a rule-based encoding
    refined = validate("ORG=Stanford.sci→compound.new: inflam↓")
    
    # Full LLM-based compression (slower, higher quality)
    result = compress_via_llm("Your English text here")
```

---

## Benchmarks

Run the built-in benchmark suite on 50 annotated samples:

```bash
semscript benchmark
```

Expected output:
```
Running benchmarks on 50 samples...

  # T-Ratio  C-Ratio   Fidelity  Sample
--------------------------------------------------------------------
  1    0.368    0.421     42.86%  Scientists at Stanford University...
  ...

SUMMARY
  Avg token ratio : 0.42  (lower = more compressed)
  Avg fidelity    : 38.5% (key-term overlap after round-trip)
```

---

## Running Tests

```bash
pip install pytest
pytest /path/to/semscript/tests/
```

---

## Architecture

```
semscript/
├── encoder.py       Rule-based English → SemScript (spaCy NLP pipeline)
├── decoder.py       SemScript → English (template reconstruction)
├── metrics.py       Compression ratio and token-count utilities
├── ollama_client.py LLM validation via semscript-deepseek on Ollama
└── cli.py           Command-line interface
```

---

## License

MIT — see LICENSE file.

---

*Part of the OpenClaw semantic toolkit.*
