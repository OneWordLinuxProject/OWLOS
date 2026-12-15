"""Tests for owl-mcpd WineHQ-like dynamic translation adapters."""

import asyncio
from pathlib import Path
import pytest

from owl_common.security import RiskTier
from owl_mcpd.registry import AdapterRegistry


def test_apt_install_translation_and_injection_guard() -> None:
    reg = AdapterRegistry()
    action = reg.translate("apt.install", {"package": "firefox"})
    assert action.risk_tier == RiskTier.SUDO_REQUIRED
    assert action.command == ["sudo", "-A", "apt-get", "install", "-y", "firefox"]
    assert "firefox" in action.preview_text

    with pytest.raises(ValueError):
        reg.translate("apt.install", {"package": "firefox; rm -rf /"})


def test_files_adapter_reads_text_and_blocks_binary(tmp_path: Path) -> None:
    reg = AdapterRegistry()
    text_file = tmp_path / "doc.md"
    text_file.write_text("# OWLOS\nTek kelimeyle Linux deneyimi.", encoding="utf-8")

    action = reg.translate("files.read_text", {"path": str(text_file)})
    assert action.risk_tier == RiskTier.READ_ONLY
    assert action.direct_result is not None
    assert "Tek kelimeyle" in action.direct_result["content"]

    bin_file = tmp_path / "bin.dat"
    bin_file.write_bytes(b"\x00\x01\x02binary")
    with pytest.raises(ValueError):
        reg.translate("files.read_text", {"path": str(bin_file)})


def test_unapproved_mutating_action_is_blocked() -> None:
    reg = AdapterRegistry()
    action = reg.translate("apt.install", {"package": "firefox"})
    res = asyncio.run(reg.execute_action(action, approved=False))
    assert res["status"] == "approval_required"

    approved_res = asyncio.run(reg.execute_action(action, approved=True))
    assert approved_res["status"] == "pty_required"
