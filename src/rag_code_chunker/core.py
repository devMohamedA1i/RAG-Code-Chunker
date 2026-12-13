"""AST-based code chunking for Python with a JS/TS fallback."""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class CodeChunk:
    name: str
    kind: str
    start_line: int
    end_line: int
    text: str
    imports: tuple[str, ...] = ()

    def with_context(self):
        if not self.imports:
            return self.text
        header = "\n".join(f"import {name}" for name in self.imports)
        return f"{header}\n\n{self.text}"

    def to_dict(self):
        return {
            "name": self.name,
            "kind": self.kind,
            "start_line": self.start_line,
            "end_line": self.end_line,
            "text": self.text,
            "imports": list(self.imports),
        }


def _imports(tree):
    names = []
    for node in tree.body:
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            names.append(node.module or "")
    return tuple(dict.fromkeys(names))


def chunk_python(source):
    tree = ast.parse(source)
    lines = source.splitlines()
    imports = _imports(tree)
    chunks = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            start = node.lineno
            end = getattr(node, "end_lineno", start) or start
            text = "\n".join(lines[start - 1 : end])
            kind = "class" if isinstance(node, ast.ClassDef) else "function"
            chunks.append(CodeChunk(node.name, kind, start, end, text, imports))
        elif isinstance(node, ast.Assign):
            text = "\n".join(lines[node.lineno - 1 : (node.end_lineno or node.lineno)])
            target = node.targets[0].id if isinstance(node.targets[0], ast.Name) else "assignment"
            chunks.append(
                CodeChunk(
                    target, "assignment", node.lineno, node.end_lineno or node.lineno, text, imports
                )
            )
    return chunks


_JS_DECL = re.compile(
    r"^(?:export\s+)?(?:async\s+)?(?:function\s+(\w+)|class\s+(\w+)|const\s+(\w+)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>)",
    re.M,
)


def chunk_javascript(source):
    lines = source.splitlines()
    imports = tuple(re.findall(r"import\s+(?:[^'\"]*from\s+)?['\"]([^'\"]+)['\"]", source))
    matches = list(_JS_DECL.finditer(source))
    chunks = []
    for index, match in enumerate(matches):
        start_line = source.count("\n", 0, match.start()) + 1
        end_offset = matches[index + 1].start() if index + 1 < len(matches) else len(source)
        end_line = source.count("\n", 0, end_offset)
        name = match.group(1) or match.group(2) or match.group(3) or "anonymous"
        kind = "class" if match.group(2) else "function"
        text = "\n".join(lines[start_line - 1 : end_line]).strip()
        if text:
            chunks.append(
                CodeChunk(name, kind, start_line, max(end_line, start_line), text, imports)
            )
    return chunks


def chunk_code(source, language="python"):
    if language in {"python", "py"}:
        return chunk_python(source)
    if language in {"javascript", "typescript", "js", "ts"}:
        return chunk_javascript(source)
    raise ValueError(f"unsupported language: {language}")


def detect_language(path):
    suffix = Path(path).suffix.lower()
    return {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".tsx": "typescript",
        ".jsx": "javascript",
    }.get(suffix, "python")
