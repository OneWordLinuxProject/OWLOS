"""Nautilus (GNOME Files) right-click extension adding 'OWL: Summarize'.

Install path on Ubuntu 26.04:
  ~/.local/share/nautilus-python/extensions/owl_nautilus_ext.py
  or /usr/share/nautilus-python/extensions/owl_nautilus_ext.py
"""

from __future__ import annotations

import subprocess
import sys
from urllib.parse import unquote, urlparse

try:
    import gi

    gi.require_version("Nautilus", "4.0")
    from gi.repository import GObject, Nautilus

    NAUTILUS_AVAILABLE = True
except (ImportError, ValueError):
    NAUTILUS_AVAILABLE = False
    GObject = None  # type: ignore[assignment]
    Nautilus = None  # type: ignore[assignment]


def uri_to_local_path(uri: str) -> str | None:
    parsed = urlparse(uri)
    if parsed.scheme != "file":
        return None
    return unquote(parsed.path)


if NAUTILUS_AVAILABLE:

    class OwlNautilusExtension(GObject.GObject, Nautilus.MenuProvider):  # type: ignore[misc]
        """Adds right-click 'OWL: Summarize' action on files in GNOME Files."""

        def get_file_items(self, files: list) -> list:
            if len(files) != 1:
                return []
            file_info = files[0]
            if file_info.is_directory():
                return []
            local_path = uri_to_local_path(file_info.get_uri())
            if not local_path:
                return []

            item = Nautilus.MenuItem(
                name="OwlNautilus::Summarize",
                label="OWL: Summarize",
                tip="Summarize the selected document with OWLOS AI",
            )
            item.connect("activate", self._on_summarize, local_path)
            return [item]

        def _on_summarize(self, _menu: object, local_path: str) -> None:
            subprocess.Popen([sys.executable, "-m", "owl_nautilus.summary_dialog", local_path])
