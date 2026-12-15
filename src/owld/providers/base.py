"""Base provider interface for owld."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolCallIntent:
    """Structured MCP tool call requested by an AI provider."""

    name: str
    arguments: dict[str, Any] = field(default_factory=dict)


@dataclass
class AIResponse:
    """Unified response returned by all owld providers."""

    text: str
    tool_call: ToolCallIntent | None = None
    suggested_command: str | None = None
    provider_name: str = "unknown"


class AIProvider(ABC):
    """Abstract base class for Local, BYOK, Subscription, OWLAI, and Mock providers."""

    name: str = "base"

    @abstractmethod
    def complete(self, system_prompt: str, user_prompt: str) -> AIResponse:
        """Run a plain text completion (used for summarization and error analysis)."""

    @abstractmethod
    def plan_chat(
        self, user_message: str, available_tools: list[dict[str, Any]]
    ) -> AIResponse:
        """Interpret a user chat message and optionally select an MCP tool call."""

    def health_check(self) -> dict[str, Any]:
        return {"provider": self.name, "ready": True}
