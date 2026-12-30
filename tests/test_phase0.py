import importlib.util
import subprocess
from pathlib import Path

import nbformat
import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_notebook_is_valid_and_every_code_cell_compiles():
    nb = nbformat.read(ROOT / "notebooks" / "00_risk_check.ipynb", as_version=4)
    nbformat.validate(nb)
    code = [c.source for c in nb.cells if c.cell_type == "code"]
    assert code
    for i, src in enumerate(code):
        src = "\n".join("" if line.startswith("!") else line for line in src.splitlines())
        compile(src, f"cell{i}", "exec")


def test_hello_app_runs_without_gpu():
    spec = importlib.util.spec_from_file_location("hello", ROOT / "hf_spaces" / "hello" / "app.py")
    app = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(app)
    assert "Hello Sowmiya!" in app.check(" Sowmiya ")
    assert "Hello friend!" in app.check(None)


@pytest.mark.parametrize("path", [".env", "recordings/a.txt", "clip.wav", "clip.m4a", "participant_data/x.csv"])
def test_private_files_are_ignored_by_git(path):
    assert subprocess.run(["git", "check-ignore", "-q", path], cwd=ROOT).returncode == 0


def test_env_example_is_tracked_and_has_no_values():
    assert subprocess.run(["git", "check-ignore", "-q", ".env.example"], cwd=ROOT).returncode == 1
    lines = (ROOT / ".env.example").read_text(encoding="utf-8").splitlines()
    assert all(l.endswith("=") for l in lines if l and not l.startswith("#"))
