"""Controlled shell command translation adapter with automatic risk classification."""

from __future__ import annotations

from typing import Any

from owl_common.security import RiskTier, classify_shell_command
from owl_mcpd.adapters.base import BaseAdapter, ToolSpec, TranslatedAction


class ShellAdapter(BaseAdapter):
    """Translates general shell commands and tags them with the appropriate RiskTier."""

    name = "shell"
    description = "Controlled Linux shell command translation and risk classification adapter"

    def list_tools(self) -> list[ToolSpec]:
        return [
            ToolSpec(
                name="shell.run",
                description="Prepare a Linux terminal command with risk tier classification.",
                input_schema={
                    "type": "object",
                    "properties": {"command": {"type": "string"}},
                    "required": ["command"],
                },
                risk_tier=RiskTier.MUTATING,
            )
        ]

    def translate(self, tool_name: str, arguments: dict[str, Any]) -> TranslatedAction:
        if tool_name != "shell.run":
            raise KeyError(f"Unknown shell tool: {tool_name}")
        cmd = str(arguments.get("command", "")).strip()
        if not cmd:
            raise ValueError("Command cannot be empty")
        tier = classify_shell_command(cmd)
        return TranslatedAction(
            tool_name=tool_name,
            adapter_name=self.name,
            risk_tier=tier,
            preview_text=f"Shell command ({tier.value}): {cmd}",
            command=["/bin/bash", "-lc", cmd],
            shell_command=cmd,
        )
