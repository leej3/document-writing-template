# {{ project_name | default('Document Project') }}

Fast-start Quarto document template with sensible defaults, CI, Docker, Pixi env, formatting and tests.

## Quick Start

- Install Pixi: https://pixi.sh
- Install Copier: `pipx install copier` or `pixi global install copier`

Create a new project from this template:

```
copier copy gh:{{ repo_url | default('your-org/document-writing-template') }} ./my-doc
cd ./my-doc
pixi install
pixi run hooks  # installs and runs pre-commit on all files
pixi run build  # renders the book
```

## What You Get

- Quarto book with chapter + appendices structure and Chicago Author-Date citations.
- Auto-formatting and linting for markdown/qmd and Python.
- Pre-commit hooks that gate CI before tests/build.
- Pixi-managed environment for consistent, reproducible runs.
- Dockerfile using Pixi to run anywhere.
- Minimal tests: formatter behavior and Quarto render smoke test.
- Optional AI helpers for OpenAI/Anthropic/Ollama/OpenRouter workflows.

## Common Tasks (Pixi)

- `pixi run format` – one-pass formatting (autoformat markdown, mdformat, ruff format).
- `pixi run hooks` – run all pre-commit hooks (used by CI).
- `pixi run check` – verify formatting/lint without modifying files.
- `pixi run test` – run tests quietly.
- `pixi run build` – render the Quarto book to `_site/`.
- `pixi run serve` – live preview (Quarto).

## Citations & CSL

This template uses Chicago Author-Date via a hosted CSL for simplicity:

```
csl: https://www.zotero.org/styles/chicago-author-date
```

Add or replace `references.bib` as needed.

## Docs to Quarto

For Google Docs syncing, see the separate `docs2quarto` Quarto extension in this workspace.
This template does not bundle it; integrate as needed.

## AI Helpers

`scripts/ai_generate.py` provides a minimal CLI wrapper supporting `openai`, `anthropic`, `ollama`, and OpenRouter (via OpenAI API).
Configure via environment variables as described in that file.

## Contributing / Template Development

- Run `pixi run hooks` before committing; CI runs it first and will fail if formatting is needed.
- Keep tests focused and quiet; prefer `-q` and small fixtures.

