from rag_code_chunker import chunk_code, chunk_python

PY = (
    "import os\n"
    "from pathlib import Path\n\n"
    "CONSTANT = 3\n\n"
    "def helper(x):\n    return x + 1\n\n"
    "class Service:\n    def run(self):\n        return helper(1)\n"
)


def test_python_chunks():
    chunks = chunk_python(PY)
    names = [c.name for c in chunks]
    assert names == ["CONSTANT", "helper", "Service"]
    helper = next(c for c in chunks if c.name == "helper")
    assert "os" in helper.imports
    assert "import os" in helper.with_context()


def test_js_chunks():
    source = "import x from 'y';\nfunction alpha() { return 1; }\nclass Beta {}\n"
    chunks = chunk_code(source, "javascript")
    assert [c.name for c in chunks] == ["alpha", "Beta"]


def test_cli(tmp_path, capsys):
    from rag_code_chunker.cli import main

    f = tmp_path / "a.py"
    f.write_text(PY)
    assert main([str(f), "--json"]) == 0
    assert '"helper"' in capsys.readouterr().out
