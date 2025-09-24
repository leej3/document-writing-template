import subprocess
from pathlib import Path


def test_uvx_copier_instantiation(tmp_path: Path):
    repo_root = Path(__file__).parents[1]
    out_dir = tmp_path / "proj"
    out_dir_parent = out_dir.parent
    # Instantiate with uvx + copier, using defaults
    subprocess.run(
        ["uvx", "copier", "copy", "--trust", "--defaults", str(repo_root), str(out_dir)],
        check=True,
        cwd=out_dir_parent,
    )

    # Basic files exist
    assert (out_dir / "_quarto.yml").exists()
    assert (out_dir / "pixi.toml").exists()
    assert (out_dir / "content" / "01-introduction.md").exists()

    # Install env and build (smoke)
    subprocess.run(["pixi", "install"], check=True, cwd=out_dir)
    # HTML-only render for speed in tests
    subprocess.run(
        ["quarto", "render", "--to", "html", "--output-dir", "_site"], check=True, cwd=out_dir
    )
    assert (out_dir / "_site" / "index.html").exists()
