"""Ubuntu/GNOME system info and GSettings translation adapter for owl-mcpd."""

from __future__ import annotations

from pathlib import Path
import platform
import shutil
from typing import Any

from owl_common.security import RiskTier
from owl_mcpd.adapters.base import BaseAdapter, ToolSpec, TranslatedAction


class SystemAdapter(BaseAdapter):
    """Translates AI system queries and GNOME GSettings actions."""

    name = "system"
    description = "Ubuntu sistem bilgisi ve GNOME GSettings çeviri adaptörü"

    def list_tools(self) -> list[ToolSpec]:
        return [
            ToolSpec(
                name="system.os_info",
                description="İşletim sistemi, çekirdek ve disk kullanım bilgilerini okur.",
                input_schema={"type": "object", "properties": {}},
                risk_tier=RiskTier.READ_ONLY,
            ),
            ToolSpec(
                name="system.gsettings_get",
                description="Bir GNOME GSettings anahtarının değerini okur.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "schema": {"type": "string"},
                        "key": {"type": "string"},
                    },
                    "required": ["schema", "key"],
                },
                risk_tier=RiskTier.READ_ONLY,
            ),
            ToolSpec(
                name="system.gsettings_set",
                description="Bir GNOME GSettings anahtarını değiştirir (kullanıcı onayı gerekir).",
                input_schema={
                    "type": "object",
                    "properties": {
                        "schema": {"type": "string"},
                        "key": {"type": "string"},
                        "value": {"type": "string"},
                    },
                    "required": ["schema", "key", "value"],
                },
                risk_tier=RiskTier.MUTATING,
            ),
        ]

    def translate(self, tool_name: str, arguments: dict[str, Any]) -> TranslatedAction:
        if tool_name == "system.os_info":
            pretty = platform.platform()
            os_release = Path("/etc/os-release")
            if os_release.exists():
                for line in os_release.read_text(encoding="utf-8", errors="ignore").splitlines():
                    if line.startswith("PRETTY_NAME="):
                        pretty = line.split("=", 1)[1].strip().strip('"')
                        break
            disk = shutil.disk_usage("/")
            return TranslatedAction(
                tool_name=tool_name,
                adapter_name=self.name,
                risk_tier=RiskTier.READ_ONLY,
                preview_text="Sistem bilgileri okundu",
                direct_result={
                    "os": pretty,
                    "kernel": platform.release(),
                    "arch": platform.machine(),
                    "disk_free_gb": round(disk.free / (1024**3), 2),
                    "disk_total_gb": round(disk.total / (1024**3), 2),
                },
            )

        if tool_name == "system.gsettings_get":
            schema = str(arguments.get("schema", "")).strip()
            key = str(arguments.get("key", "")).strip()
            if not schema or not key:
                raise ValueError("schema ve key zorunludur")
            cmd = ["gsettings", "get", schema, key]
            return TranslatedAction(
                tool_name=tool_name,
                adapter_name=self.name,
                risk_tier=RiskTier.READ_ONLY,
                preview_text=f"GNOME ayarı okunuyor: {schema} {key}",
                command=cmd,
                shell_command=f"gsettings get {schema} {key}",
            )

        if tool_name == "system.gsettings_set":
            schema = str(arguments.get("schema", "")).strip()
            key = str(arguments.get("key", "")).strip()
            value = str(arguments.get("value", "")).strip()
            if not schema or not key or not value:
                raise ValueError("schema, key ve value zorunludur")
            cmd = ["gsettings", "set", schema, key, value]
            return TranslatedAction(
                tool_name=tool_name,
                adapter_name=self.name,
                risk_tier=RiskTier.MUTATING,
                preview_text=f"GNOME ayarı değiştirilecek: {schema} {key} -> {value}",
                command=cmd,
                shell_command=f"gsettings set {schema} {key} {value}",
            )

        raise KeyError(f"Unknown system tool: {tool_name}")
