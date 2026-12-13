# rag-code-chunker

AST-based Python/JS/TS chunker splitting cleanly on functions/classes with import context.
Written in Python for RAG pipelines and local search, it runs locally and its test suite is fully testable offline.

## Problem

Fixed-size code splits break functions mid-block and lose imports. This chunker uses Python AST boundaries (and a JS/TS declaration fallback) so each chunk is a complete definition.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Chunk a Python file:

```bash
rag-code-chunker service.py --with-context --json > chunks.json
```

3. Chunk TypeScript:

```bash
rag-code-chunker app.ts --language typescript
```

## Architecture

Python chunks come from top-level function/class/assignment AST nodes with module imports attached. JS/TS chunks split on function/class/arrow declarations and collect import specifiers.

## Usage

```python
from rag_code_chunker import chunk_python

for chunk in chunk_python(source):
    print(chunk.name, chunk.with_context())
```

CLI flags: positional `input`, `--language`, `--json`, and `--with-context`.

## License

Apache-2.0. See [LICENSE](LICENSE).
