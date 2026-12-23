"""Command line interface: report similar texts as CSV."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from .duplicates import find_duplicates, find_overlap


def read_texts(path: Path, column: str | None) -> list[str]:
    """Read one text per line, or one column of a CSV file."""
    with path.open(encoding="utf-8-sig", newline="") as handle:
        if column is None:
            return [line.rstrip("\r\n") for line in handle]
        reader = csv.DictReader(handle)
        if column not in (reader.fieldnames or []):
            raise SystemExit(f"error: no column named {column!r} in {path}")
        return [row[column] or "" for row in reader]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="arabic-text-audit",
        description="Find similar Arabic texts in one file or across two files.",
    )
    parser.add_argument("file", type=Path)
    parser.add_argument("other", type=Path, nargs="?", help="compare with this file")
    parser.add_argument("--column", help="CSV column that holds the text")
    parser.add_argument("--threshold", type=float, default=0.8)
    parser.add_argument("--ngram", type=int, default=4)
    args = parser.parse_args(argv)

    try:
        texts = read_texts(args.file, args.column)
        if args.other:
            other = read_texts(args.other, args.column)
            matches = find_overlap(texts, other, args.threshold, args.ngram)
        else:
            other = texts
            matches = find_duplicates(texts, args.threshold, args.ngram)
    except (OSError, ValueError) as error:
        raise SystemExit(f"error: {error}") from error

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["left", "right", "similarity", "left_text", "right_text"])
    for m in matches:
        writer.writerow(
            [m.left, m.right, f"{m.similarity:.3f}", texts[m.left], other[m.right]]
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
