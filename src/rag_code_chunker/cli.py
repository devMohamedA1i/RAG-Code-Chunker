"""CLI for rag-code-chunker."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import chunk_code, detect_language


def build_parser():
    p = argparse.ArgumentParser(
        prog="rag-code-chunker",
        description="Chunk code on function/class boundaries with import context.",
    )
    p.add_argument("input", type=Path)
    p.add_argument("--language")
    p.add_argument("--json", action="store_true")
    p.add_argument("--with-context", action="store_true", help="prepend imports to each chunk")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        source = args.input.read_text(encoding="utf-8")
        chunks = chunk_code(source, args.language or detect_language(args.input))
        if args.json:
            print(json.dumps([c.to_dict() for c in chunks], indent=2))
        else:
            for chunk in chunks:
                print(f"--- {chunk.kind} {chunk.name} lines {chunk.start_line}-{chunk.end_line}")
                print(chunk.with_context() if args.with_context else chunk.text)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
