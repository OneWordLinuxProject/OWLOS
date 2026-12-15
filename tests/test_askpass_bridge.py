"""Tests for the secure one-shot SUDO_ASKPASS bridge."""

import subprocess

from owl_terminal_mode.askpass_bridge import AskpassBridge


def test_askpass_bridge_delivers_password_and_cleans_up() -> None:
    called = {"count": 0}

    def on_request(submit):
        called["count"] += 1
        submit("super-secret-local-only")

    with AskpassBridge(on_request=on_request) as bridge:
        proc = subprocess.run(
            [str(bridge.script_path)],
            capture_output=True,
            text=True,
            timeout=5.0,
        )
        assert proc.returncode == 0
        assert proc.stdout.strip() == "super-secret-local-only"
        assert called["count"] == 1
        sock_path = bridge.socket_path

    # Temp socket directory must be deleted on close
    assert not sock_path.exists()


def test_askpass_bridge_cancel_exits_nonzero() -> None:
    with AskpassBridge(on_request=lambda submit: submit(None)) as bridge:
        proc = subprocess.run(
            [str(bridge.script_path)],
            capture_output=True,
            text=True,
            timeout=5.0,
        )
        assert proc.returncode != 0
        assert proc.stdout == ""
