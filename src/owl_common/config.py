"""Configuration and agent preset management for OWLOS."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import os
from pathlib import Path
import tomllib
from typing import Any


PRESET_DEFAULTS: dict[str, dict[str, bool]] = {
    "full_agentic": {
        "nautilus_actions": True,
        "terminal_lightbulb": True,
        "chat_terminal": True,
        "mcp_daemon": True,
    },
    "semi_agentic": {
        "nautilus_actions": True,
        "terminal_lightbulb": True,
        "chat_terminal": True,
        "mcp_daemon": True,
    },
    "minimal_agent": {
        "nautilus_actions": True,
        "terminal_lightbulb": True,
        "chat_terminal": False,
        "mcp_daemon": False,
    },
}


@dataclass
class ProviderConfig:
    """User-selected AI engine configuration."""

    kind: str = "mock"  # mock | local | byok | subscription | owlai
    local_backend: str = "ollama"  # ollama | openai_compat
    local_url: str = "http://127.0.0.1:11434"
    local_model: str = "llama3.2"
    byok_vendor: str = "openai"  # openai | gemini | anthropic
    byok_api_key: str = ""
    byok_model: str = "gpt-4o-mini"
    byok_base_url: str = ""
    subscription_provider: str = ""
    subscription_token: str = ""
    owlai_waitlist_email: str = ""
    owlai_access_code: str = ""
    owlai_endpoint: str = "https://api.owlai.onewordlinux.org/v1"


@dataclass
class AgentConfig:
    """Subiquity/Settings agent preset and module toggles."""

    preset: str = "semi_agentic"  # full_agentic | semi_agentic | minimal_agent
    nautilus_actions: bool = True
    terminal_lightbulb: bool = True
    chat_terminal: bool = True
    mcp_daemon: bool = True


@dataclass
class OwlConfig:
    """Top-level OWLOS user configuration."""

    provider: ProviderConfig = field(default_factory=ProviderConfig)
    agent: AgentConfig = field(default_factory=AgentConfig)

    def apply_preset(self, preset: str) -> None:
        if preset not in PRESET_DEFAULTS:
            raise ValueError(f"Unknown preset: {preset}")
        self.agent.preset = preset
        for key, value in PRESET_DEFAULTS[preset].items():
            setattr(self.agent, key, value)


def get_config_path() -> Path:
    env_path = os.environ.get("OWL_CONFIG_PATH")
    if env_path:
        return Path(env_path)
    xdg_config = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg_config) if xdg_config else Path.home() / ".config"
    return base / "owl" / "config.toml"


def _toml_value(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    escaped = str(value).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return f'"{escaped}"'


def _serialize_config(cfg: OwlConfig) -> str:
    lines: list[str] = [
        "# OWLOS Configuration (~/.config/owl/config.toml)",
        "",
        "[provider]",
    ]
    for k, v in asdict(cfg.provider).items():
        lines.append(f"{k} = {_toml_value(v)}")
    lines.append("")
    lines.append("[agent]")
    for k, v in asdict(cfg.agent).items():
        lines.append(f"{k} = {_toml_value(v)}")
    lines.append("")
    return "\n".join(lines)


SYSTEM_DEFAULTS_PATH = Path("/etc/owl/defaults.toml")


def load_config(path: Path | None = None) -> OwlConfig:
    target = path or get_config_path()
    cfg = OwlConfig()
    effective = target if target.exists() else (SYSTEM_DEFAULTS_PATH if path is None and SYSTEM_DEFAULTS_PATH.exists() else None)
    if effective is None:
        return cfg
    with effective.open("rb") as fh:
        raw = tomllib.load(fh)
    provider_raw = raw.get("provider", {})
    for k, v in provider_raw.items():
        if hasattr(cfg.provider, k):
            setattr(cfg.provider, k, v)
    agent_raw = raw.get("agent", {})
    for k, v in agent_raw.items():
        if hasattr(cfg.agent, k):
            setattr(cfg.agent, k, v)
    return cfg


def save_config(cfg: OwlConfig, path: Path | None = None) -> Path:
    target = path or get_config_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    content = _serialize_config(cfg)
    target.write_text(content, encoding="utf-8")
    os.chmod(target, 0o600)
    return target
