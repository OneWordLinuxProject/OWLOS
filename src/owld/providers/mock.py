"""Deterministic MockProvider for offline testing and zero-config demos."""

from __future__ import annotations

import re
from typing import Any

from owld.providers.base import AIProvider, AIResponse, ToolCallIntent


class MockProvider(AIProvider):
    """Rule-based offline provider so OWLOS flows can be tested without API keys."""

    name = "mock"

    def complete(self, system_prompt: str, user_prompt: str) -> AIResponse:
        if "SUMMARIZE" in system_prompt.upper():
            lines = [ln.strip() for ln in user_prompt.splitlines() if ln.strip()]
            word_count = len(user_prompt.split())
            preview = " ".join(lines[:3])[:280]
            summary = (
                f"Summary ({word_count} words, {len(lines)} lines):\n"
                f"• Key content: {preview}"
            )
            return AIResponse(text=summary, provider_name="mock")

        if "TERMINAL_ERROR" in system_prompt.upper():
            return self._diagnose_terminal_error(user_prompt)

        return AIResponse(
            text=f"[OWL Mock] Request received: {user_prompt[:120]}",
            provider_name="mock",
        )

    def _diagnose_terminal_error(self, prompt: str) -> AIResponse:
        lower = prompt.lower()
        if "permission denied" in lower or "are you root" in lower:
            cmd_match = re.search(r"Command:\s*(.+)", prompt)
            orig = cmd_match.group(1).strip() if cmd_match else ""
            fix = f"sudo {orig}" if orig and not orig.startswith("sudo ") else "sudo !!"
            return AIResponse(
                text="Permission denied: this command requires administrative (sudo) privileges.",
                suggested_command=fix,
                provider_name="mock",
            )
        if "command not found" in lower or "not found" in lower:
            m = re.search(r"([a-z0-9][a-z0-9+.\-]+):\s*(?:command )?not found", lower)
            pkg = m.group(1) if m else "package-name"
            return AIResponse(
                text=f"'{pkg}' is not installed. You can install it via APT.",
                suggested_command=f"sudo apt-get install -y {pkg}",
                provider_name="mock",
            )
        if "no such file or directory" in lower:
            return AIResponse(
                text="The target file or directory was not found. Check the current directory with `ls -la`.",
                suggested_command="ls -la",
                provider_name="mock",
            )
        return AIResponse(
            text="The command exited with a non-zero status code. Check the error output above.",
            suggested_command=None,
            provider_name="mock",
        )

    def plan_chat(
        self, user_message: str, available_tools: list[dict[str, Any]]
    ) -> AIResponse:
        msg = user_message.strip()
        lower = msg.lower()

        install_en = re.match(r"^(?:install|kur)\s+([a-z0-9][a-z0-9+.\-]+)$", lower)
        install_tr = re.match(r"^([a-z0-9][a-z0-9+.\-]+)\s+(?:kur|yükle)$", lower)
        match = install_en or install_tr
        if match:
            pkg = match.group(1)
            return AIResponse(
                text=f"Prepared APT installation for '{pkg}'. Your approval is required.",
                tool_call=ToolCallIntent(name="apt.install", arguments={"package": pkg}),
                provider_name="mock",
            )

        remove_en = re.match(r"^(?:remove|uninstall|kaldır)\s+([a-z0-9][a-z0-9+.\-]+)$", lower)
        remove_tr = re.match(r"^([a-z0-9][a-z0-9+.\-]+)\s+(?:kaldır|sil)$", lower)
        rmatch = remove_en or remove_tr
        if rmatch:
            pkg = rmatch.group(1)
            return AIResponse(
                text=f"Prepared APT removal for '{pkg}'. Your approval is required.",
                tool_call=ToolCallIntent(name="apt.remove", arguments={"package": pkg}),
                provider_name="mock",
            )

        if any(k in lower for k in ("system info", "os info", "disk", "sistem bilgisi")):
            return AIResponse(
                text="Reading system information.",
                tool_call=ToolCallIntent(name="system.os_info", arguments={}),
                provider_name="mock",
            )

        run_match = re.match(r"^(?:run|çalıştır)\s+(.+)$", msg, flags=re.IGNORECASE)
        if run_match:
            cmd = run_match.group(1).strip()
            return AIResponse(
                text=f"Prepared command: `{cmd}`",
                tool_call=ToolCallIntent(name="shell.run", arguments={"command": cmd}),
                provider_name="mock",
            )

        return AIResponse(
            text="Ready! Try commands like 'install firefox', 'system info', or 'run ls -la'.",
            provider_name="mock",
        )
