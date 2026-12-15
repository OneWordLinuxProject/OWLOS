"""Dynamic adapter registry for owl-mcpd (WineHQ-like translation layer)."""

from __future__ import annotations

import asyncio
from typing import Any

from owl_common.security import RiskTier, requires_approval
from owl_mcpd.adapters.apt_adapter import AptAdapter
from owl_mcpd.adapters.base import BaseAdapter, TranslatedAction
from owl_mcpd.adapters.files_adapter import FilesAdapter
from owl_mcpd.adapters.shell_adapter import ShellAdapter
from owl_mcpd.adapters.system_adapter import SystemAdapter


class AdapterRegistry:
    """Detects available Linux app/subsystem adapters and routes MCP tool calls."""

    def __init__(self, adapters: list[BaseAdapter] | None = None) -> None:
        candidates = adapters or [
            AptAdapter(),
            FilesAdapter(),
            SystemAdapter(),
            ShellAdapter(),
        ]
        self._adapters: dict[str, BaseAdapter] = {}
        self._tool_map: dict[str, BaseAdapter] = {}
        for adapter in candidates:
            if adapter.detect():
                self.register_adapter(adapter)

    def register_adapter(self, adapter: BaseAdapter) -> None:
        self._adapters[adapter.name] = adapter
        for tool in adapter.list_tools():
            self._tool_map[tool.name] = adapter

    def list_adapters(self) -> list[dict[str, Any]]:
        return [
            {
                "name": adapter.name,
                "description": adapter.description,
                "tools": [t.name for t in adapter.list_tools()],
            }
            for adapter in self._adapters.values()
        ]

    def list_tools(self) -> list[dict[str, Any]]:
        tools: list[dict[str, Any]] = []
        for adapter in self._adapters.values():
            for spec in adapter.list_tools():
                tools.append(spec.to_mcp_dict())
        return tools

    def translate(self, tool_name: str, arguments: dict[str, Any]) -> TranslatedAction:
        adapter = self._tool_map.get(tool_name)
        if adapter is None:
            raise KeyError(f"Desteklenmeyen MCP aracı: {tool_name}")
        return adapter.translate(tool_name, arguments)

    async def execute_action(
        self, action: TranslatedAction, approved: bool = False
    ) -> dict[str, Any]:
        """Execute a translated action if policy allows it."""
        if requires_approval(action.risk_tier) and not approved:
            return {
                "status": "approval_required",
                "action": action.to_dict(),
            }

        if action.direct_result is not None:
            return {
                "status": "ok",
                "action": action.to_dict(),
                "result": action.direct_result,
            }

        if action.risk_tier == RiskTier.SUDO_REQUIRED:
            # Sudo actions must be executed via Chat-Terminal's interactive askpass PTY bridge
            return {
                "status": "pty_required",
                "action": action.to_dict(),
            }

        if not action.command:
            return {"status": "error", "error": "Çalıştırılacak komut bulunamadı"}

        proc = await asyncio.create_subprocess_exec(
            *action.command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        return {
            "status": "ok" if proc.returncode == 0 else "failed",
            "returncode": proc.returncode,
            "stdout": stdout.decode("utf-8", errors="replace"),
            "stderr": stderr.decode("utf-8", errors="replace"),
            "action": action.to_dict(),
        }
