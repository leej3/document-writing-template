#!/usr/bin/env python3
import os
import subprocess
import sys
from pathlib import Path

EXCLUDE_DIRS = {
    ".pixi",
    ".venv",
    "venv",
    "_site",
    ".quarto",
    "output",
    "node_modules",
    ".git",
    "template/.pixi",
}


def run(cmd: list[str], cwd: Path | None = None) -> None:
    subprocess.run(cmd, check=True, cwd=str(cwd) if cwd else None)


def collect_markdown(root: Path) -> list[str]:
    paths: list[str] = []
    for r, dirs, files in os.walk(root):
        # prune
        pruned = []
        for d in dirs:
            p = Path(r) / d
            rel = p.relative_to(root)
            if any(str(rel).startswith(ex) for ex in EXCLUDE_DIRS):
                continue
            pruned.append(d)
        dirs[:] = pruned
        for f in files:
            if f.endswith(".md"):
                paths.append(str(Path(r) / f))
    return paths


def task_format() -> None:
    files = collect_markdown(Path("."))
    if files:
        run(["python", "-m", "mdformat", "--wrap", "no", *files])
    run(["python", "-m", "ruff", "format"])


def task_check() -> None:
    files = collect_markdown(Path("."))
    if files:
        run(["python", "-m", "mdformat", "--wrap", "no", "--check", *files])
    run(["python", "-m", "ruff", "check"])


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in {"format", "check"}:
        print("Usage: repo_tasks.py [format|check]")
        return 2
    cmd = sys.argv[1]
    if cmd == "format":
        task_format()
    elif cmd == "check":
        task_check()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
