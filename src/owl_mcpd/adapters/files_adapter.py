"""Filesystem translation adapter for owl-mcpd (read-only summarization & inspection)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from owl_common.security import RiskTier
from owl_mcpd.adapters.base import BaseAdapter, ToolSpec, TranslatedAction


MAX_READ_BYTES = 256 * 1024  # 256 KiB cap for safe summarization


class FilesAdapter(BaseAdapter):
    """Translates file inspection intents into safe local read operations."""

    name = "files"
    description = "Filesystem inspection and summarization adapter"

    def list_tools(self) -> list[ToolSpec]:
        return [
            ToolSpec(
                name="files.read_text",
                description="Safely read a text document within size limits.",
                input_schema={
                    "type": "object",
                    "properties": {"path": {"type": "string"}},
                    "required": ["path"],
                },
                risk_tier=RiskTier.READ_ONLY,
            ),
            ToolSpec(
                name="files.list_dir",
                description="List files and subdirectories in a directory.",
                input_schema={
                    "type": "object",
                    "properties": {"path": {"type": "string"}},
                    "required": ["path"],
                },
                risk_tier=RiskTier.READ_ONLY,
            ),
        ]

    def translate(self, tool_name: str, arguments: dict[str, Any]) -> TranslatedAction:
        raw_path = arguments.get("path")
        if not isinstance(raw_path, str) or not raw_path.strip():
            raise ValueError("A valid file path is required")
        target = Path(raw_path).expanduser().resolve()

        if tool_name == "files.read_text":
            if not target.exists() or not target.is_file():
                raise FileNotFoundError(f"File not found: {target}")
            raw_bytes = target.read_bytes()[:MAX_READ_BYTES]
            if b"\x00" in raw_bytes[:1024]:
                raise ValueError("Binary files cannot be read directly as text")
            text = raw_bytes.decode("utf-8", errors="replace")
            truncated = target.stat().st_size > MAX_READ_BYTES
            return TranslatedAction(
                tool_name=tool_name,
                adapter_name=self.name,
                risk_tier=RiskTier.READ_ONLY,
                preview_text=f"Read file: {target.name}",
                direct_result={
                    "path": str(target),
                    "name": target.name,
                    "size_bytes": target.stat().st_size,
                    "truncated": truncated,
                    "content": text,
                },
            )

        if tool_name == "files.list_dir":
            if not target.exists() or not target.is_dir():
                raise NotADirectoryError(f"Directory not found: {target}")
            entries = sorted(
                [{"name": p.name, "is_dir": p.is_dir()} for p in target.iterdir()],
                key=lambda item: (not item["is_dir"], item["name"].lower()),
            )[:200]
            return TranslatedAction(
                tool_name=tool_name,
                adapter_name=self.name,
                risk_tier=RiskTier.READ_ONLY,
                preview_text=f"Listed directory: {target}",
                direct_result={"path": str(target), "entries": entries},
            )

        raise KeyError(f"Unknown files tool: {tool_name}")
