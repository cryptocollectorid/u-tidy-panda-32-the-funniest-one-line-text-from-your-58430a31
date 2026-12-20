#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""The funniest one-line text from your alarm clock after the fifth snooze.

Writes a single line (1-139 characters) to /output/entry.txt, or to the
path in the ENTRY_OUTPUT_PATH environment variable when set. The line is
validated before writing and read back afterwards to verify it landed
exactly as intended.

Robustness notes: the write is atomic (a temporary file in the target
directory, flushed and fsynced, then os.replace()d into place), so a
crash or a concurrent reader never observes a half-written entry; an
empty ENTRY_OUTPUT_PATH falls back to the default instead of crashing
on Path(''); and filesystem errors are reported on stderr with a
non-zero exit code rather than a raw traceback.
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
    """Enforce the bounty gate: exactly one line of 1-139 characters.

    Beyond length and newlines, reject surrounding whitespace (which would
    make the visible line shorter than the counted one) and any control
    characters other than the printable text the gate expects, so a
    future edit to ENTRY cannot smuggle in invisible padding or a
    terminal escape that still passes a naive length check.
    """
    if not isinstance(line, str):
        raise TypeError(f"entry must be str, got {type(line).__name__}")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if line != line.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in line):
        raise ValueError("entry must not contain control characters")
    if not 1 <= len(line) <= MAX_LENGTH:
        raise ValueError(f"entry must be 1-{MAX_LENGTH} characters, got {len(line)}")


def write_atomically(output_path: Path, text: str) -> None:
    """Write text via a same-directory temp file, then os.replace().

    Same-directory placement keeps the rename on one filesystem (so it
    is atomic), and the temp file is cleaned up if anything fails
    before the rename, leaving any previous entry untouched.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = output_path.with_name(output_path.name + ".tmp")
    try:
        with tmp_path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, output_path)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise


def main() -> int:
    validate(ENTRY)
    # An empty env var is a misconfiguration, not a request for Path('.').
    output_path = Path(os.environ.get("ENTRY_OUTPUT_PATH") or DEFAULT_OUTPUT)
    try:
        write_atomically(output_path, ENTRY + "\n")
        written = output_path.read_text(encoding="utf-8").rstrip("\n")
    except OSError as exc:
        print(f"failed to write entry to {output_path}: {exc}", file=sys.stderr)
        return 1

    # Read back and verify byte-for-byte (minus the trailing newline).
    if written != ENTRY:
        print(f"verification failed: wrote {ENTRY!r}, read {written!r}", file=sys.stderr)
        return 1
    validate(written)
    print(f"{written} ({len(written)} characters) -> {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
