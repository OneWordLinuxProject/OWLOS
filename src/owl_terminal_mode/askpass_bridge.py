"""Secure one-shot SUDO_ASKPASS bridge isolating passwords from LLM and shell history."""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import socket
import sys
import tempfile
import threading
from typing import Callable


_ASKPASS_HELPER_TEMPLATE = """#!{python}
import socket, sys

sock_path = {sock_path!r}
with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
    s.settimeout(120.0)
    s.connect(sock_path)
    s.sendall(b"ASK\\n")
    data = b""
    while True:
        chunk = s.recv(4096)
        if not chunk:
            break
        data += chunk
        if b"\\n" in data:
            break
text = data.decode("utf-8", errors="replace").rstrip("\\n")
if text.startswith("OK:"):
    sys.stdout.write(text[3:] + "\\n")
    sys.stdout.flush()
    sys.exit(0)
sys.exit(1)
"""


class AskpassBridge:
    """Private 0600 Unix socket + temporary SUDO_ASKPASS helper script."""

    def __init__(self, on_request: Callable[[Callable[[str | None], None]], None]) -> None:
        self._on_request = on_request
        self._tmpdir = Path(tempfile.mkdtemp(prefix="owl-askpass-"))
        os.chmod(self._tmpdir, 0o700)
        self.socket_path = self._tmpdir / "askpass.sock"
        self.script_path = self._tmpdir / "askpass.py"
        self._server_sock: socket.socket | None = None
        self._thread: threading.Thread | None = None
        self._closed = threading.Event()

    def start(self) -> Path:
        self._server_sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self._server_sock.bind(str(self.socket_path))
        os.chmod(self.socket_path, 0o600)
        self._server_sock.listen(1)
        self._server_sock.settimeout(0.5)

        script_src = _ASKPASS_HELPER_TEMPLATE.format(
            python=sys.executable,
            sock_path=str(self.socket_path),
        )
        self.script_path.write_text(script_src, encoding="utf-8")
        os.chmod(self.script_path, 0o700)

        self._thread = threading.Thread(target=self._serve_loop, daemon=True)
        self._thread.start()
        return self.script_path

    def _serve_loop(self) -> None:
        assert self._server_sock is not None
        while not self._closed.is_set():
            try:
                conn, _ = self._server_sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break

            with conn:
                try:
                    _ = conn.recv(64)
                    done_event = threading.Event()
                    holder: dict[str, str | None] = {"password": None}

                    def submit(password: str | None) -> None:
                        holder["password"] = password
                        done_event.set()

                    self._on_request(submit)
                    done_event.wait(timeout=120.0)
                    pwd = holder["password"]
                    if pwd is not None:
                        conn.sendall(f"OK:{pwd}\n".encode("utf-8"))
                    else:
                        conn.sendall(b"CANCEL\n")
                except OSError:
                    pass

    def close(self) -> None:
        self._closed.set()
        if self._server_sock is not None:
            try:
                self._server_sock.close()
            except OSError:
                pass
            self._server_sock = None
        if self._thread is not None:
            self._thread.join(timeout=1.5)
            self._thread = None
        shutil.rmtree(self._tmpdir, ignore_errors=True)

    def __enter__(self) -> "AskpassBridge":
        self.start()
        return self

    def __exit__(self, *_args: object) -> None:
        self.close()
