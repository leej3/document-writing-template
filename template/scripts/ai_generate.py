#!/usr/bin/env python3
"""
Minimal AI generation helper. Dependencies are optional; install via conda-forge if needed.
- openai (OPENAI_API_KEY)
- anthropic (ANTHROPIC_API_KEY)
- ollama (local)
- openrouter (OPENROUTER_API_KEY; uses OpenAI client with custom base_url)
"""

import argparse
import os
from pathlib import Path


def gen_openai(model: str, prompt: str, base_url: str | None = None) -> str:
    try:
        from openai import OpenAI
    except Exception as e:
        raise SystemExit("openai package not available; install from conda-forge") from e
    client = OpenAI(base_url=base_url) if base_url else OpenAI()
    resp = client.chat.completions.create(
        model=model, messages=[{"role": "user", "content": prompt}], temperature=0.2
    )
    return resp.choices[0].message.content or ""


def gen_anthropic(model: str, prompt: str) -> str:
    try:
        import anthropic
    except Exception as e:
        raise SystemExit("anthropic package not available; install from conda-forge") from e
    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=model,
        max_tokens=1200,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return "".join(getattr(block, "text", "") for block in msg.content)


def gen_ollama(model: str, prompt: str) -> str:
    try:
        import ollama
    except Exception as e:
        raise SystemExit("ollama package not available; install from conda-forge") from e
    host = os.environ.get("OLLAMA_HOST")
    if host:
        ollama.client(host=host)
    resp = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}])
    return resp.get("message", {}).get("content", "")


def main() -> int:
    p = argparse.ArgumentParser(description="Generate text with AI providers")
    p.add_argument("--prompt", required=True, help="Prompt text or a file path")
    p.add_argument("--out", required=True, help="Output file path")
    p.add_argument(
        "--provider", choices=["openai", "anthropic", "ollama", "openrouter"], default="openai"
    )
    p.add_argument("--model", default="gpt-4o-mini")
    args = p.parse_args()

    prompt_text = args.prompt
    path = Path(args.prompt)
    if path.exists():
        prompt_text = path.read_text(encoding="utf-8")

    if args.provider == "openai":
        out = gen_openai(args.model, prompt_text)
    elif args.provider == "openrouter":
        out = gen_openai(args.model, prompt_text, base_url="https://openrouter.ai/api/v1")
    elif args.provider == "anthropic":
        out = gen_anthropic(args.model, prompt_text)
    else:
        out = gen_ollama(args.model, prompt_text)

    Path(args.out).write_text(out, encoding="utf-8")
    print(f"Wrote {len(out)} chars to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
