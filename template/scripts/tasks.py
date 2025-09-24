#!/usr/bin/env python3
import argparse
import os
import subprocess
from pathlib import Path


def _run(cmd: list[str], cwd: Path | None = None) -> None:
    subprocess.run(cmd, check=True, cwd=str(cwd) if cwd else None)


def task_format() -> None:
    # 1) Custom formatter (walks the tree)
    _run(["python", "scripts/autoformat-markdown.py"])  # relies on CWD
    # 2) mdformat only on repo files (exclude env dirs)
    files = []
    for root, dirs, filenames in os.walk("."):
        # prune env/build dirs
        dirs[:] = [
            d
            for d in dirs
            if d
            not in {".pixi", ".venv", "venv", "_site", ".quarto", "output", "node_modules", ".git"}
        ]
        for fn in filenames:
            if fn.endswith(".md"):
                files.append(os.path.join(root, fn))
    if files:
        _run(["python", "-m", "mdformat", "--wrap", "no", *files])
    # 3) ruff format
    _run(["python", "-m", "ruff", "format"])


def task_check() -> None:
    # 1) Custom formatter check
    _run(["python", "scripts/autoformat-markdown.py", "--check"])
    # 2) mdformat check
    files = []
    for root, dirs, filenames in os.walk("."):
        dirs[:] = [
            d
            for d in dirs
            if d
            not in {".pixi", ".venv", "venv", "_site", ".quarto", "output", "node_modules", ".git"}
        ]
        for fn in filenames:
            if fn.endswith(".md"):
                files.append(os.path.join(root, fn))
    if files:
        _run(["python", "-m", "mdformat", "--wrap", "no", "--check", *files])
    # 3) ruff check
    _run(["python", "-m", "ruff", "check"])


def task_hooks() -> None:
    if (Path(".git")).exists():
        _run(["python", "-m", "pre_commit", "run", "--all-files", "--show-diff-on-failure"])
    else:
        print("No .git directory; running format instead")
        task_format()


def main() -> int:
    p = argparse.ArgumentParser(description="Task runner")
    p.add_argument("cmd", choices=["format", "check", "hooks"], help="Task to run")
    args = p.parse_args()

    if args.cmd == "format":
        task_format()
    elif args.cmd == "check":
        task_check()
    elif args.cmd == "hooks":
        task_hooks()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
