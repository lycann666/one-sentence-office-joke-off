#!/usr/bin/env python3
"""The One-Sentence Office Joke-Off — make.fun entry (v3).

Writes the winning one-sentence office joke to /output/entry.txt
(or --output PATH for local testing), then always verifies the file
with a read-back byte check: UTF-8 text, 1-199 characters, not only
whitespace, exactly one sentence, no leading/trailing whitespace.
Deterministic, no network, no randomness, no dependencies.

Exit codes: 0 = written and verified, 1 = invalid joke or bad write,
2 = argument error (argparse).
"""

import argparse
import sys
from pathlib import Path

JOKE = (
    "I asked my manager for feedback and he said 'great job,' "
    "which I later learned was his copy-paste reply to the layoff list."
)

DEFAULT_OUTPUT = Path("/output/entry.txt")


def validate(text: str) -> list:
    """Return a list of gate failures for *text* (empty means valid)."""
    errors = []
    if not 1 <= len(text) <= 199:
        errors.append(f"length {len(text)} outside 1-199 characters")
    if text.strip() == "":
        errors.append("text is only whitespace")
    if text != text.strip():
        errors.append("leading or trailing whitespace")
    if text.count(".") != 1 or not text.endswith("."):
        errors.append("must be exactly one sentence ending in a period")
    return errors


def write_and_verify(path: Path) -> tuple:
    """Write JOKE as exact UTF-8 bytes (no trailing newline) and verify
    by reading the file back. Returns (chars, byte_count, errors)."""
    payload = JOKE.encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    data = path.read_bytes()
    errors = []
    if data != payload:
        errors.append("read-back bytes differ from the joke")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return 0, len(data), ["file is not valid UTF-8"]
    errors.extend(validate(text))
    return len(text), len(data), errors


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the office joke entry.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,
                        help="Destination file (default: /output/entry.txt).")
    parser.add_argument("--print", action="store_true",
                        help="Print the joke to stdout as well.")
    parser.add_argument("--self-check", action="store_true",
                        help="Report chars/bytes/valid after writing.")
    args = parser.parse_args(argv)

    errors = validate(JOKE)
    if errors:
        print("INVALID JOKE: " + "; ".join(errors), file=sys.stderr)
        return 1

    chars, byte_count, errors = write_and_verify(args.output)

    if args.print:
        print(JOKE)

    if args.self_check or errors:
        print(f"chars={chars} bytes={byte_count} valid={not errors}")
    if errors:
        print("FAIL: " + "; ".join(errors), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
