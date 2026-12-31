"""research/ is left out of the site's image, so nothing the site runs may read it."""
import ast
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SITE = sorted(p.relative_to(REPO).as_posix() for folder in ("app", "engine", "db", "alembic", "scripts")
              for p in (REPO / folder).rglob("*.py"))


def test_the_image_leaves_research_out():
    lines = (REPO / ".dockerignore").read_text(encoding="utf-8").split()
    assert "research" in lines and "tests" in lines


@pytest.mark.parametrize("path", ["Dockerfile", "entrypoint.sh", "requirements.txt"])
def test_the_start_up_files_name_nothing_in_research(path):
    assert "research" not in (REPO / path).read_text(encoding="utf-8")


@pytest.mark.parametrize("path", SITE)
def test_no_site_file_imports_or_opens_anything_in_research(path):
    """Imports, and strings that are not docstrings: a path has to be one."""
    tree = ast.parse((REPO / path).read_text(encoding="utf-8"))
    docs = {id(node.body[0].value) for node in ast.walk(tree)
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
            and node.body and isinstance(node.body[0], ast.Expr)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert not any(name.name.split(".")[0] == "research" for name in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert (node.module or "").split(".")[0] != "research"
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
            assert node.value != "research" and "research/" not in node.value, node.value
