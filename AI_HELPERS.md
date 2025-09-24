# AI Helpers (Template Repo)

The template includes `scripts/ai_generate.py` in the generated project, offering optional support for:

- OpenAI (`openai`)
- Anthropic (`anthropic`)
- Ollama (`ollama`)
- OpenRouter (via `openai` with custom base URL)

Dependencies are not installed by default. Add them with Pixi (conda-forge) in the generated project if you plan to use the helper. For example:

```
pixi add -e dev openai anthropic ollama httpx -c conda-forge
```

Note: pre-commit will create its own hook environments (using PyPI); your project can remain conda-forge only.
