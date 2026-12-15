"""Smoke tests for GNOME extensions, Terminal AI Mode, Nautilus helper, and shell hook syntax."""

import json
from pathlib import Path
import subprocess

from owl_gnome_bridge import cli as gnome_bridge_cli
from owl_nautilus import extension as nautilus_ext
from owl_nautilus import summary_dialog
from owl_terminal_mode import ai_mode


def test_extension_and_terminal_modules_import_cleanly() -> None:
    assert hasattr(ai_mode, "run_ai_repl")
    assert hasattr(ai_mode, "run_error_lightbulb")
    assert hasattr(summary_dialog, "OwlSummarizeApp")
    assert hasattr(gnome_bridge_cli, "main")


def test_gnome_shell_extension_metadata_and_files() -> None:
    ext_dir = Path(__file__).resolve().parents[1] / "extensions" / "gnome-shell" / "owl@onewordlinux.org"
    meta_path = ext_dir / "metadata.json"
    assert meta_path.exists()
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    assert meta["uuid"] == "owl@onewordlinux.org"
    assert (ext_dir / "extension.js").exists()
    assert (ext_dir / "prefs.js").exists()


def test_nautilus_uri_decoding() -> None:
    assert nautilus_ext.uri_to_local_path("file:///home/user/Document%201.pdf") == "/home/user/Document 1.pdf"
    assert nautilus_ext.uri_to_local_path("https://example.com/test") is None


def test_shell_hook_bash_syntax() -> None:
    hook = Path(__file__).resolve().parents[1] / "src" / "owl_terminal_mode" / "owl-shell-hook.sh"
    res = subprocess.run(["bash", "-n", str(hook)], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
