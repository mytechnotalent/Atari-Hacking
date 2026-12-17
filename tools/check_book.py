#!/usr/bin/env python3
"""
check_book.py - lightweight checks on the Atari Hacking book sources.

Checks:
  1. Every Markdown file is ASCII only.
  2. Every preamble and chapter has a Checkpoint section.
  3. Every build chapter and hack chapter has an Exercises section.
  4. Every Markdown file ends with a Next section, except README files,
     syllabus, research-notes, and sources.

Usage:
    python3 tools/check_book.py
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "CHAPTERS")


def main():
    errors = []
    files = [os.path.join(ROOT, "README.md"), os.path.join(BOOK, "README.md")]
    for name in sorted(os.listdir(BOOK)):
        if name.endswith(".md"):
            files.append(os.path.join(BOOK, name))

    for path in files:
        with open(path, "rb") as f:
            raw = f.read()
        try:
            text = raw.decode("ascii")
        except UnicodeDecodeError as exc:
            errors.append("%s: non-ASCII byte at offset %d" % (path, exc.start))
            continue
        rel = os.path.relpath(path, ROOT)
        base = os.path.basename(path)
        is_chapter = base.startswith("chapter-")
        is_preamble = base.startswith("preamble-")
        is_appendix = base.startswith("appendix-")
        is_root = base in ("README.md", "syllabus.md", "research-notes.md", "sources.md")

        if is_chapter or is_preamble:
            if "## Checkpoint" not in text:
                errors.append("%s: missing ## Checkpoint" % rel)
        if is_chapter:
            if "## Exercises" not in text:
                errors.append("%s: missing ## Exercises" % rel)
        if (is_chapter or is_preamble or is_appendix) and "## Next" not in text:
            errors.append("%s: missing ## Next" % rel)
        if is_root:
            continue
        if "<<" in text:
            # Atari Development's convention: no heredocs in any file.
            errors.append("%s: contains a heredoc marker <<" % rel)

    if errors:
        for e in errors:
            print("FAIL:", e)
        return 1
    print("Book checks passed: %d files, ASCII only, checkpoints present." % len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
