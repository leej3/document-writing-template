# AI Helpers

This project optionally supports using AI providers to generate text.

Supported providers (install their Python packages via conda-forge if needed):

- OpenAI (`openai`): uses `OPENAI_API_KEY`
- Anthropic (`anthropic`): uses `ANTHROPIC_API_KEY`
- Ollama (`ollama`): local service; optional `OLLAMA_HOST`
- OpenRouter (via OpenAI client with custom `base_url`): uses `OPENROUTER_API_KEY`

Usage:

```
pixi run python scripts/ai_generate.py --prompt PROMPT --out content/ai-draft.md \
  --provider openai --model gpt-4o-mini
```

Note: Dependencies are not installed by default. Add them with Pixi (conda-forge) if needed, for example:

```
pixi add -e dev openai anthropic ollama httpx -c conda-forge
```

Pre-commit manages its own hook environments; your project dependencies can remain conda-forge only.
