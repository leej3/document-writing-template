# Document Writing Template (Copier + Quarto)

This repository is a Copier template for building robust Quarto document projects with reproducible environments (Pixi/conda-forge), formatting, linting, CI, and examples.

## Use the Template

- Install uv (recommended):

  - macOS (Homebrew): `brew install uv`
  - Script: `curl -LsSf https://astral.sh/uv/install.sh | sh`

- Instantiate a project from this template with uvx (non-interactive):

```
uvx copier copy --trust --defaults \
  -d project_name="My Document" \
  -d project_slug="my-doc" \
  -d author_name="Your Name" \
  -d include_examples=true \
  -d formats="html,pdf,docx" \
  -d enable_docker=true \
  -d enable_ci=true \
  -d year="2025" \
  gh:python-ai-solutions/document-writing-template ./my-doc
```

If Copier extensions are needed (e.g., `jinja2-time`):

```
uvx --with jinja2-time copier copy --trust --defaults gh:python-ai-solutions/document-writing-template ./my-doc
```

Or instantiate from a local path (when developing this repo):

```
# From this project root:
uvx copier copy --trust --defaults \
  -d project_name="My Document" -d project_slug="my-doc" -d author_name="Your Name" \
  -d include_examples=true -d formats="html,pdf,docx" -d enable_docker=true -d enable_ci=true -d year="2025" \
  . ./my-doc

```

## Repo Structure

- `template/` – All files copied into new projects (Quarto project, CI, tests, scripts, etc.).
- Root – Template management: `copier.yml`, repo-level tests/docs.

## Repo-level Tests (uvx + Copier)

See `tests/test_instantiation.py` for an automated instantiation + build smoke test.
