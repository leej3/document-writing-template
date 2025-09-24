import subprocess
from pathlib import Path


def test_quarto_renders(tmp_path: Path):
    proj_root = Path(__file__).parents[1]
    build_dir = tmp_path / "_site"
    subprocess.run(
        ["quarto", "render", "--to", "html", "--output-dir", str(build_dir)],
        check=True,
        cwd=proj_root,
    )
    assert (build_dir / "index.html").exists()
