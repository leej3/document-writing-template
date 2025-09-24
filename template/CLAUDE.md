# Guidance for AI Assistants

Goals

- Help authors produce clean, citable, multi-file Quarto documents.
- Keep changes minimal, focused, and reversible.

Principles

- Use Pixi tasks: `format`, `hooks`, `check`, `test`, `build`, `serve`.
- Don’t rename files or move chapters unless asked.
- Keep markdown one sentence per line; avoid wrapping.
- Use Chicago Author-Date citations; prefer `[@key]` inline.
- Cross-reference figures/tables with IDs (e.g., `@tbl-sample`).

When formatting

- Run `scripts/autoformat-markdown.py` before `mdformat --wrap no`.
- If conflicts arise, prefer the custom formatter’s output.

When adding references

- Update `references.bib`; ensure keys match in text.

When errors occur

- Share the exact command and stderr snippet.
- Propose a minimal fix and verify with `pixi run test`.
