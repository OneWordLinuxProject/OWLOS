"""Deterministic MockProvider for offline testing and zero-config MVP demos."""

from __future__ import annotations

import re
from typing import Any

from owld.providers.base import AIProvider, AIResponse, ToolCallIntent


class MockProvider(AIProvider):
    """Rule-based offline provider so OWLOS flows can be tested without API keys."""

    name = "mock"

    def complete(self, system_prompt: str, user_prompt: str) -> AIResponse:
        if "ÖZETLE" in system_prompt.upper() or "SUMMARIZE" in system_prompt.upper():
            lines = [ln.strip() for ln in user_prompt.splitlines() if ln.strip()]
            word_count = len(user_prompt.split())
            preview = " ".join(lines[:3])[:280]
            summary = (
                f"Belge Özeti ({word_count} kelime, {len(lines)} satır):\n"
                f"• Ana içerik: {preview}"
            )
            return AIResponse(text=summary, provider_name="mock")

        if "TERMINAL_ERROR" in system_prompt.upper():
            return self._diagnose_terminal_error(user_prompt)

        return AIResponse(
            text=f"[OWL Mock] İsteğiniz alındı: {user_prompt[:120]}",
            provider_name="mock",
        )

    def _diagnose_terminal_error(self, prompt: str) -> AIResponse:
        lower = prompt.lower()
        if "permission denied" in lower or "are you root" in lower:
            cmd_match = re.search(r"Komut:\s*(.+)", prompt)
            orig = cmd_match.group(1).strip() if cmd_match else ""
            fix = f"sudo {orig}" if orig and not orig.startswith("sudo ") else "sudo !!"
            return AIResponse(
                text="Yetki hatası (Permission denied): Bu işlem yönetici (sudo) izni gerektiriyor.",
                suggested_command=fix,
                provider_name="mock",
            )
        if "command not found" in lower or "not found" in lower:
            m = re.search(r"([a-z0-9][a-z0-9+.\-]+):\s*(?:command )?not found", lower)
            pkg = m.group(1) if m else "ilgili-paket"
            return AIResponse(
                text=f"'{pkg}' komutu sistemde yüklü değil. APT üzerinden kurabilirsiniz.",
                suggested_command=f"sudo apt-get install -y {pkg}",
                provider_name="mock",
            )
        if "no such file or directory" in lower:
            return AIResponse(
                text="Belirtilen dosya veya dizin bulunamadı. Mevcut dizini `ls -la` ile kontrol edebilirsiniz.",
                suggested_command="ls -la",
                provider_name="mock",
            )
        return AIResponse(
            text="Komut sıfırdan farklı bir çıkış koduyla sonlandı. Çıktıdaki hata mesajını kontrol edin.",
            suggested_command=None,
            provider_name="mock",
        )

    def plan_chat(
        self, user_message: str, available_tools: list[dict[str, Any]]
    ) -> AIResponse:
        msg = user_message.strip()
        lower = msg.lower()

        # Pattern: "<pkg> kur" or "install <pkg>"
        install_tr = re.match(r"^([a-z0-9][a-z0-9+.\-]+)\s+(?:kur|yükle)$", lower)
        install_en = re.match(r"^(?:install|kur)\s+([a-z0-9][a-z0-9+.\-]+)$", lower)
        match = install_tr or install_en
        if match:
            pkg = match.group(1)
            return AIResponse(
                text=f"'{pkg}' paketini APT üzerinden kurmak için komutu hazırladım. Onayınız gerekiyor.",
                tool_call=ToolCallIntent(name="apt.install", arguments={"package": pkg}),
                provider_name="mock",
            )

        # Pattern: "<pkg> kaldır" or "remove <pkg>"
        remove_tr = re.match(r"^([a-z0-9][a-z0-9+.\-]+)\s+(?:kaldır|sil)$", lower)
        remove_en = re.match(r"^(?:remove|kaldır)\s+([a-z0-9][a-z0-9+.\-]+)$", lower)
        rmatch = remove_tr or remove_en
        if rmatch:
            pkg = rmatch.group(1)
            return AIResponse(
                text=f"'{pkg}' paketini kaldırmak için komutu hazırladım. Onayınız gerekiyor.",
                tool_call=ToolCallIntent(name="apt.remove", arguments={"package": pkg}),
                provider_name="mock",
            )

        # Pattern: system info
        if any(k in lower for k in ("sistem bilgisi", "os info", "disk", "sistem durumu")):
            return AIResponse(
                text="Sistem bilgilerini okuyorum.",
                tool_call=ToolCallIntent(name="system.os_info", arguments={}),
                provider_name="mock",
            )

        # Pattern: explicit shell run "çalıştır <cmd>" or "run <cmd>"
        run_match = re.match(r"^(?:çalıştır|run)\s+(.+)$", msg, flags=re.IGNORECASE)
        if run_match:
            cmd = run_match.group(1).strip()
            return AIResponse(
                text=f"Komut hazırlandı: `{cmd}`",
                tool_call=ToolCallIntent(name="shell.run", arguments={"command": cmd}),
                provider_name="mock",
            )

        return AIResponse(
            text=(
                "Anlaşıldı! Örnek olarak 'Firefox kur', 'sistem bilgisi' veya "
                "'çalıştır ls -la' yazabilirsiniz."
            ),
            provider_name="mock",
        )
