"""The price door's level check runs inside pull.no_network() (the owner's ruling 2.7 on report 01a, 14 Dec 2026:
"The level check's script runs inside no_network from now on"). It reads saved files only and makes no call;
this makes that true instead of assumed (RULES.md, 7 Dec 2026). The script is read, not run."""
from __future__ import annotations

import ast
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "research" / "workstreams" / "phase-1" / "price_door_level_check.py"


def _main_block(tree: ast.Module) -> ast.If:
    for node in tree.body:
        if (isinstance(node, ast.If) and isinstance(node.test, ast.Compare) and isinstance(node.test.left, ast.Name)
                and node.test.left.id == "__name__"):
            return node
    raise AssertionError("the script has no `if __name__ == \"__main__\":` block")


def test_the_level_check_runs_its_main_inside_no_network():
    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    block = _main_block(tree)

    assert len(block.body) == 1 and isinstance(block.body[0], ast.With), "the main block is not one `with`"
    (item,) = block.body[0].items
    call = item.context_expr
    assert isinstance(call, ast.Call) and ast.unparse(call.func) == "pull.no_network", ast.unparse(call)
    assert any(isinstance(node, ast.Call) and ast.unparse(node.func) == "main" for node in ast.walk(block.body[0])), \
        "main() is not called inside the `with`"


def test_the_level_check_imports_pull_from_the_lab():
    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    imported = {alias.name for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module == "research.lab"
                for alias in node.names}

    assert "pull" in imported
