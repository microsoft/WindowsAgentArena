"""Offline unit tests for strict window matching and /save_state in VM server main.py."""

import ast
import pathlib


SERVER_MAIN = pathlib.Path(__file__).resolve().parent / "main.py"


def test_no_window_title_compared_to_window_object():
    src = SERVER_MAIN.read_text(encoding="utf-8")
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            seg = ast.unparse(node)
            assert seg != "wnd.title == wnd", f"Found broken comparison `{seg}` at line {node.lineno}"


def test_save_state_reads_snapshot_name_without_keyerror():
    src = SERVER_MAIN.read_text(encoding="utf-8")
    tree = ast.parse(src)
    save_fn = next(
        n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "save_state"
    )
    fn_src = ast.unparse(save_fn)
    assert "request.form['file_path']" not in fn_src
    assert "snapshot_name" in fn_src
