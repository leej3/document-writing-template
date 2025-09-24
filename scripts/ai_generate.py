#!/usr/bin/env python3
"""
Minimal AI generation helper supporting providers:
- openai (OPENAI_API_KEY)
- anthropic (ANTHROPIC_API_KEY)
- ollama (local service)
- openrouter (OPENROUTER_API_KEY; uses OpenAI client with custom base_url)

Usage:
  pixi run python scripts/ai_generate.py --prompt PROMPT --out content/ai-draft.md \
      --provider openai --model gpt-4o-mini

Environment variables:
  OPENAI_API_KEY, ANTHROPIC_API_KEY, OPENROUTER_API_KEY
  OLLAMA_HOST (optional; default http://localhost:11434)
"""

import argparse
import os
from pathlib import Path


def gen_openai(model: str, prompt: str, base_url: str | None = None) -> str:
    from openai import OpenAI

    client = OpenAI(base_url=base_url) if base_url else OpenAI()
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return resp.choices[0].message.content or ""


def gen_anthropic(model: str, prompt: str) -> str:
    import anthropic

    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=model,
        max_tokens=1200,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    # Concatenate text parts
    return "".join(block.text for block in msg.content if hasattr(block, "text"))


def gen_ollama(model: str, prompt: str) -> str:
    import ollama

    host = os.environ.get("OLLAMA_HOST")
    if host:
        ollama.client(host=host)
    resp = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}])
    return resp.get("message", {}).get("content", "")


def main() -> int:
    p = argparse.ArgumentParser(description="Generate text with AI providers")
    p.add_argument("--prompt", required=True, help="Prompt text or a file path")
    p.add_argument("--out", required=True, help="Output file path")
    p.add_argument("--provider", choices=["openai", "anthropic", "ollama", "openrouter"], default="openai")
    p.add_argument("--model", default="gpt-4o-mini")
    args = p.parse_args()

    prompt_text = args.prompt
    if Path(args.prompt).exists():
        prompt_text = Path(args.prompt).read_text(encoding="utf-8")

    if args.provider == "openai":
        out = gen_openai(args.model, prompt_text)
    elif args.provider == "openrouter":
        base_url = "https://openrouter.ai/api/v1"
        out = gen_openai(args.model, prompt_text, base_url=base_url)
    elif args.provider == "anthropic":
        out = gen_anthropic(args.model, prompt_text)
    else:
        out = gen_ollama(args.model, prompt_text)

    Path(args.out).write_text(out, encoding="utf-8")
    print(f"Wrote {len(out)} chars to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

