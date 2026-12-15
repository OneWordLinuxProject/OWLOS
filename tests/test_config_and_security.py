"""Tests for owl_common configuration, presets, and tiered security."""

from pathlib import Path

from owl_common.config import OwlConfig, load_config, save_config
from owl_common.security import RiskTier, classify_shell_command, requires_approval, requires_password


def test_config_roundtrip_and_presets(tmp_path: Path) -> None:
    cfg_path = tmp_path / "config.toml"
    cfg = OwlConfig()
    cfg.provider.kind = "owlai"
    cfg.provider.owlai_waitlist_email = "user@example.com"
    cfg.apply_preset("minimal_agent")

    save_config(cfg, cfg_path)
    loaded = load_config(cfg_path)

    assert loaded.provider.kind == "owlai"
    assert loaded.provider.owlai_waitlist_email == "user@example.com"
    assert loaded.agent.preset == "minimal_agent"
    assert loaded.agent.nautilus_actions is True
    assert loaded.agent.terminal_lightbulb is True
    assert loaded.agent.chat_terminal is False
    assert loaded.agent.mcp_daemon is False


def test_tiered_security_classification() -> None:
    assert classify_shell_command("ls -la") == RiskTier.READ_ONLY
    assert classify_shell_command("apt-cache search firefox") == RiskTier.READ_ONLY
    assert classify_shell_command("gsettings get org.gnome.desktop.interface color-scheme") == RiskTier.READ_ONLY

    assert classify_shell_command("rm -rf /tmp/testdir") == RiskTier.MUTATING
    assert classify_shell_command("gsettings set org.gnome.desktop.interface color-scheme prefer-dark") == RiskTier.MUTATING
    assert classify_shell_command("echo hi > /tmp/out.txt") == RiskTier.MUTATING

    assert classify_shell_command("sudo apt install firefox") == RiskTier.SUDO_REQUIRED
    assert classify_shell_command("apt-get install -y firefox") == RiskTier.SUDO_REQUIRED
    assert classify_shell_command("systemctl restart ssh") == RiskTier.SUDO_REQUIRED

    assert requires_approval(RiskTier.READ_ONLY) is False
    assert requires_approval(RiskTier.MUTATING) is True
    assert requires_approval(RiskTier.SUDO_REQUIRED) is True
    assert requires_password(RiskTier.MUTATING) is False
    assert requires_password(RiskTier.SUDO_REQUIRED) is True
