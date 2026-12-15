"""Base classes for owl-mcpd dynamic translation adapters."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from typing import Any

from owl_common.security import RiskTier, requires_approval, requires_password


@dataclass
class ToolSpec:
    """MCP-compatible tool descriptor exposed to AI models."""

    name: str
    description: str
    input_schema: dict[str, Any]
    risk_tier: RiskTier

    def to_mcp_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": self.input_schema,
            "owlRiskTier": self.risk_tier.value,
        }


@dataclass
class TranslatedAction:
    """Native Linux action translated from an AI MCP/tool request."""

    tool_name: str
    adapter_name: str
    risk_tier: RiskTier
    preview_text: str
    command: list[str] | None = None
    shell_command: str | None = None
    direct_result: dict[str, Any] | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["risk_tier"] = self.risk_tier.value
        data["requires_approval"] = requires_approval(self.risk_tier)
        data["requires_password"] = requires_password(self.risk_tier)
        return data


class BaseAdapter(ABC):
    """WineHQ-like compatibility adapter translating MCP calls to native Linux apps."""

    name: str = "base"
    description: str = ""

    def detect(self) -> bool:
        """Return True if the target Linux app/subsystem is available on this host."""
        return True

    @abstractmethod
    def list_tools(self) -> list[ToolSpec]:
        """Return MCP tool definitions supported by this adapter."""

    @abstractmethod
    def translate(self, tool_name: str, arguments: dict[str, Any]) -> TranslatedAction:
        """Translate a tool call into a native Linux command or direct read-only result."""
