"""Lightweight GTK4/Libadwaita document summary dialog invoked by Nautilus or CLI."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
import threading

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk

from owl_common.ipc import get_socket_path, rpc_call


def summarize_file_via_owld(file_path: str) -> dict:
    return rpc_call(get_socket_path("owld"), "owl.summarize_file", {"path": file_path})


class SummaryWindow(Adw.ApplicationWindow):
    def __init__(self, app: Adw.Application, file_path: Path) -> None:
        super().__init__(application=app, title=f"OWL Summary — {file_path.name}")
        self.set_default_size(560, 420)
        self.file_path = file_path

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        header = Adw.HeaderBar()
        copy_btn = Gtk.Button(label="Copy")
        copy_btn.connect("clicked", self._on_copy)
        header.pack_end(copy_btn)
        root.append(header)

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        content.set_margin_top(12)
        content.set_margin_bottom(12)
        content.set_margin_start(14)
        content.set_margin_end(14)

        self.meta_lbl = Gtk.Label(label=f"Document: {file_path}", xalign=0.0, ellipsize=3)
        self.meta_lbl.add_css_class("dim-label")
        content.append(self.meta_lbl)

        self.buffer = Gtk.TextBuffer()
        self.buffer.set_text("Summarizing document...")
        view = Gtk.TextView(buffer=self.buffer)
        view.set_editable(False)
        view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)

        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)
        scroll.set_child(view)
        content.append(scroll)

        root.append(content)
        self.set_content(root)
        self._load_summary()

    def _load_summary(self) -> None:
        def _worker() -> None:
            try:
                res = summarize_file_via_owld(str(self.file_path))
                summary = res.get("summary", "Unable to generate summary.")
                prov = res.get("provider", "unknown")
                GLib.idle_add(self.buffer.set_text, summary)
                GLib.idle_add(
                    self.meta_lbl.set_label,
                    f"Document: {self.file_path.name}  •  Engine: {prov}",
                )
            except Exception as exc:
                GLib.idle_add(
                    self.buffer.set_text,
                    f"Error while summarizing:\n{exc}\n\nMake sure `owld` and `owl-mcpd` services are running.",
                )

        threading.Thread(target=_worker, daemon=True).start()

    def _on_copy(self, _btn: Gtk.Button) -> None:
        start, end = self.buffer.get_bounds()
        text = self.buffer.get_text(start, end, True)
        display = Gdk.Display.get_default()
        if display is not None:
            display.get_clipboard().set(text)


class OwlSummarizeApp(Adw.Application):
    def __init__(self, file_path: Path) -> None:
        super().__init__(application_id="org.onewordlinux.Summarize")
        self.file_path = file_path

    def do_activate(self) -> None:
        win = SummaryWindow(self, self.file_path)
        win.present()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="OWLOS one-click document summarizer")
    parser.add_argument("path", help="Path to the document to summarize")
    parser.add_argument("--cli", action="store_true", help="Print summary to stdout without opening a GTK window")
    args = parser.parse_args(argv)

    target = Path(args.path).expanduser().resolve()
    if args.cli:
        res = summarize_file_via_owld(str(target))
        print(res.get("summary", ""))
        return

    app = OwlSummarizeApp(target)
    app.run([sys.argv[0]])


if __name__ == "__main__":
    main()
