import pathlib

import importlib.util


def load_formatter():
    script = pathlib.Path(__file__).parents[1] / "scripts" / "autoformat-markdown.py"
    spec = importlib.util.spec_from_file_location("autoformat", script)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)  # type: ignore[attr-defined]
    return mod.MarkdownFormatter


def test_inline_bullets_split():
    MarkdownFormatter = load_formatter()
    fmt = MarkdownFormatter()
    text = "This line - item one - item two"  # inline bullets
    out = fmt.format_content(text)
    assert "- item one" in out and "- item two" in out


def test_citation_spacing_fixed():
    MarkdownFormatter = load_formatter()
    fmt = MarkdownFormatter()
    text = "Text[@doe2020]andmore"
    out = fmt.format_content(text)
    assert "Text [@doe2020] andmore" in out

