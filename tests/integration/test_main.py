import runpy
import sys
from unittest.mock import MagicMock
import pytest
import src.main as main_mod


def test_main_returns_app_exit_code(monkeypatch):
    app = MagicMock()
    app.exec.return_value = 0
    window = MagicMock()

    monkeypatch.setattr(main_mod, "QApplication", MagicMock(return_value=app))
    # Replace MainWindow with the actual window class imported in src/main.py if different
    monkeypatch.setattr(main_mod, "MainWindow", MagicMock(return_value=window))

    assert main_mod.main() == 0
    window.show.assert_called_once_with()
    app.exec.assert_called_once_with()


def test_main_dunder_main_raises_system_exit(monkeypatch):
    app = MagicMock()
    app.exec.return_value = 0
    window = MagicMock()

    monkeypatch.setattr("PySide6.QtWidgets.QApplication", MagicMock(return_value=app))
    monkeypatch.setattr("src.gui.main_window.MainWindow", MagicMock(return_value=window))
    monkeypatch.delitem(sys.modules, "src.main", raising=False)

    with pytest.raises(SystemExit) as exc_info:
        runpy.run_module("src.main", run_name="__main__")

    assert exc_info.value.code == 0

def test_main_sys_path_guard_inserts_root(monkeypatch: pytest.MonkeyPatch) -> None:
    from pathlib import Path

    main_path = Path(main_mod.__file__).resolve()
    root_str = str(main_path.parents[1])
    monkeypatch.setattr(sys, "path", [p for p in sys.path if p != root_str])

    source = main_path.read_text(encoding="utf-8")
    guard_block = "\n".join(source.splitlines()[:12]) + "\n"
    ns: dict[str, object] = {"__file__": str(main_path)}
    exec(compile(guard_block, str(main_path), "exec"), ns)

    assert sys.path[0] == root_str