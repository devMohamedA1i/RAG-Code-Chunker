"""AST-based code chunking."""

from .core import CodeChunk, chunk_code, chunk_javascript, chunk_python, detect_language

__version__ = "0.1.0"
__all__ = ["CodeChunk", "chunk_code", "chunk_javascript", "chunk_python", "detect_language"]
