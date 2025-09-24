# Agent Guidance

Scope: entire repository and generated projects

- Prefer Pixi tasks over raw commands (`format`, `hooks`, `check`, `test`, `build`).
- Keep output concise. Use `pytest -q` and avoid verbose logging.
- Do not introduce overlapping task names with binaries (e.g., avoid a task named `pre-commit`).
- For markdown, first run `scripts/autoformat-markdown.py`, then `mdformat --wrap no`.
- Preserve Quarto structure (book chapters and appendices). Avoid heavy restructuring.
- In CI, run hooks -> tests -> build, and fail early if hooks change files.
