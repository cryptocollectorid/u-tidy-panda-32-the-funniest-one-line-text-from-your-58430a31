#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""The funniest one-line text from your alarm clock after the fifth snooze.

Writes a single line (1-139 characters) to /output/entry.txt, or to the
path in the ENTRY_OUTPUT_PATH environment variable when set. The line is
validated before writing and read back afterwards to verify it landed
exactly as intended.
"""

import os
import sys
from pathlib import Path

# Drafts considered (pairwise): a blanket/floor/meeting line, a broken
# 6 a.m. run promise, an "accomplice" line, and a custody-of-the-blanket
# line. The winner stacks three relatable beats -- last night's lie, the
# imminent meeting, and the alarm giving up and joining the crime.
ENTRY = (
    "Snooze five: last night's 'early night' was a lie, the meeting's "
    "in 20, and I'm not your alarm anymore — I'm your accomplice."
)

MAX_LENGTH = 139
DEFAULT_OUTPUT = "/output/entry.txt"


def validate(line: str) -> None:
    """Enforce the bounty gate: exactly one line of 1-139 characters."""
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not 1 <= len(line) <= MAX_LENGTH:
        raise ValueError(f"entry must be 1-{MAX_LENGTH} characters, got {len(line)}")


def main() -> int:
    validate(ENTRY)
    output_path = Path(os.environ.get("ENTRY_OUTPUT_PATH", DEFAULT_OUTPUT))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(ENTRY + "\n", encoding="utf-8")

    # Read back and verify byte-for-byte (minus the trailing newline).
    written = output_path.read_text(encoding="utf-8").rstrip("\n")
    if written != ENTRY:
        print(f"verification failed: wrote {ENTRY!r}, read {written!r}", file=sys.stderr)
        return 1
    validate(written)
    print(f"{written} ({len(written)} characters) -> {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
