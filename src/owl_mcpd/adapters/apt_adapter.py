"""APT package manager translation adapter for owl-mcpd."""

from __future__ import annotations

import re
import shutil
from typing import Any

from owl_common.security import RiskTier
from owl_mcpd.adapters.base import BaseAdapter, ToolSpec, TranslatedAction


_PKG_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9+.\-]{0,127}$")


def _validate_package_name(raw: Any) -> str:
    if not isinstance(raw, str) or not _PKG_NAME_RE.match(raw.strip().lower()):
        raise ValueError(f"Geçersiz APT paket adı: {raw!r}")
    return raw.strip().lower()


class AptAdapter(BaseAdapter):
    """Translates AI package intents into Ubuntu APT commands."""

    name = "apt"
    description = "Ubuntu APT paket yönetimi çeviri adaptörü"

    def detect(self) -> bool:
        return shutil.which("apt-get") is not None or shutil.which("apt") is not None

    def list_tools(self) -> list[ToolSpec]:
        return [
            ToolSpec(
                name="apt.install",
                description="Ubuntu APT üzerinden paket kurar (sudo yetkisi gerektirir).",
                input_schema={
                    "type": "object",
                    "properties": {"package": {"type": "string"}},
                    "required": ["package"],
                },
                risk_tier=RiskTier.SUDO_REQUIRED,
            ),
            ToolSpec(
                name="apt.remove",
                description="Ubuntu APT üzerinden paket kaldırır (sudo yetkisi gerektirir).",
                input_schema={
                    "type": "object",
                    "properties": {"package": {"type": "string"}},
                    "required": ["package"],
                },
                risk_tier=RiskTier.SUDO_REQUIRED,
            ),
            ToolSpec(
                name="apt.search",
                description="APT depolarında paket arar (salt-okunur).",
                input_schema={
                    "type": "object",
                    "properties": {"query": {"type": "string"}},
                    "required": ["query"],
                },
                risk_tier=RiskTier.READ_ONLY,
            ),
            ToolSpec(
                name="apt.info",
                description="Bir APT paketinin ayrıntılarını gösterir (salt-okunur).",
                input_schema={
                    "type": "object",
                    "properties": {"package": {"type": "string"}},
                    "required": ["package"],
                },
                risk_tier=RiskTier.READ_ONLY,
            ),
        ]

    def translate(self, tool_name: str, arguments: dict[str, Any]) -> TranslatedAction:
        if tool_name == "apt.install":
            pkg = _validate_package_name(arguments.get("package"))
            cmd = ["sudo", "-A", "apt-get", "install", "-y", pkg]
            return TranslatedAction(
                tool_name=tool_name,
                adapter_name=self.name,
                risk_tier=RiskTier.SUDO_REQUIRED,
                preview_text=f"'{pkg}' paketi APT ile kurulacak: sudo apt-get install -y {pkg}",
                command=cmd,
                shell_command=f"sudo apt-get install -y {pkg}",
                metadata={"package": pkg},
            )

        if tool_name == "apt.remove":
            pkg = _validate_package_name(arguments.get("package"))
            cmd = ["sudo", "-A", "apt-get", "remove", "-y", pkg]
            return TranslatedAction(
                tool_name=tool_name,
                adapter_name=self.name,
                risk_tier=RiskTier.SUDO_REQUIRED,
                preview_text=f"'{pkg}' paketi kaldırılacak: sudo apt-get remove -y {pkg}",
                command=cmd,
                shell_command=f"sudo apt-get remove -y {pkg}",
                metadata={"package": pkg},
            )

        if tool_name == "apt.search":
            query = str(arguments.get("query", "")).strip()
            if not query or len(query) > 100:
                raise ValueError("Geçersiz arama sorgusu")
            cmd = ["apt-cache", "search", query]
            return TranslatedAction(
                tool_name=tool_name,
                adapter_name=self.name,
                risk_tier=RiskTier.READ_ONLY,
                preview_text=f"APT paket araması: {query}",
                command=cmd,
                shell_command=f"apt-cache search {query}",
            )

        if tool_name == "apt.info":
            pkg = _validate_package_name(arguments.get("package"))
            cmd = ["apt-cache", "show", pkg]
            return TranslatedAction(
                tool_name=tool_name,
                adapter_name=self.name,
                risk_tier=RiskTier.READ_ONLY,
                preview_text=f"'{pkg}' paket bilgileri okunuyor",
                command=cmd,
                shell_command=f"apt-cache show {pkg}",
            )

        raise KeyError(f"Unknown apt tool: {tool_name}")
