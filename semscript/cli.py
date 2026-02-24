"""
cli.py — Command-line interface for the semscript package.

Usage:
    semscript compress <file>
    semscript decode <file>
    semscript benchmark
    semscript validate <file>
"""

from __future__ import annotations

import sys
from pathlib import Path


def _read_file(path_str: str) -> str:
    p = Path(path_str)
    if not p.exists():
        print(f"Error: file not found: {path_str}", file=sys.stderr)
        sys.exit(1)
    return p.read_text(encoding="utf-8").strip()


def cmd_compress(args: list[str]) -> None:
    if not args:
        print("Usage: semscript compress <file>", file=sys.stderr)
        sys.exit(1)
    text = _read_file(args[0])
    from semscript.encoder import encode
    from semscript.metrics import compression_stats

    use_ollama = "--ollama" in args
    result = encode(text, use_ollama=use_ollama)
    stats = compression_stats(text, result)

    print("=== SemScript Output ===")
    print(result)
    print()
    print("=== Compression Stats ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")


def cmd_decode(args: list[str]) -> None:
    if not args:
        print("Usage: semscript decode <file>", file=sys.stderr)
        sys.exit(1)
    text = _read_file(args[0])
    from semscript.decoder import decode

    print(decode(text))


def cmd_benchmark(_args: list[str]) -> None:
    # Import and run eval
    import importlib.util
    import os

    eval_path = Path(__file__).parent.parent / "benchmarks" / "eval.py"
    if not eval_path.exists():
        print(f"Benchmark eval not found at {eval_path}", file=sys.stderr)
        sys.exit(1)
    spec = importlib.util.spec_from_file_location("eval", eval_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.main()


def cmd_validate(args: list[str]) -> None:
    if not args:
        print("Usage: semscript validate <file>", file=sys.stderr)
        sys.exit(1)
    text = _read_file(args[0])
    from semscript.ollama_client import validate, is_available

    if not is_available():
        print(
            "Warning: Ollama server not reachable. Returning original.",
            file=sys.stderr,
        )
        print(text)
        return
    print(validate(text))


COMMANDS = {
    "compress": cmd_compress,
    "decode": cmd_decode,
    "benchmark": cmd_benchmark,
    "validate": cmd_validate,
}


def main() -> None:
    argv = sys.argv[1:]
    if not argv or argv[0] in ("-h", "--help"):
        print(
            "semscript — Semantic compression toolkit\n"
            "\nCommands:\n"
            "  compress <file> [--ollama]  Encode file to SemScript\n"
            "  decode   <file>             Decode SemScript to English\n"
            "  benchmark                   Run benchmark suite\n"
            "  validate <file>             LLM-validate a SemScript file\n"
        )
        return

    cmd = argv[0]
    rest = argv[1:]

    if cmd not in COMMANDS:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        sys.exit(1)

    COMMANDS[cmd](rest)


if __name__ == "__main__":
    main()
