"""Local AI provider (Ollama and OpenAI-compatible local servers like llama.cpp)."""

from __future__ import annotations

import json
from typing import Any
import urllib.error
import urllib.request

from owl_common.config import ProviderConfig
from owld.providers.base import AIProvider, AIResponse, ToolCallIntent


def _http_post_json(
    url: str, payload: dict[str, Any], headers: dict[str, str] | None = None, timeout: float = 45.0
) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    req_headers = {"Content-Type": "application/json"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, data=data, headers=req_headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _extract_tool_json(text: str) -> tuple[str, ToolCallIntent | None]:
    """Parse optional fenced JSON tool call block from LLM output."""
    stripped = text.strip()
    start = stripped.find("{")
    end = stripped.rfind("}")
    if start != -1 and end > start:
        candidate = stripped[start : end + 1]
        try:
            obj = json.loads(candidate)
            if isinstance(obj, dict) and isinstance(obj.get("tool"), str):
                reply = str(obj.get("reply", "")).strip() or "İşlem hazırlandı."
                args = obj.get("arguments")
                if not isinstance(args, dict):
                    args = {}
                return reply, ToolCallIntent(name=obj["tool"], arguments=args)
        except json.JSONDecodeError:
            pass
    return stripped, None


class LocalProvider(AIProvider):
    """Connects to local Ollama or llama.cpp OpenAI-compatible servers."""

    name = "local"

    def __init__(self, cfg: ProviderConfig) -> None:
        self.cfg = cfg

    def complete(self, system_prompt: str, user_prompt: str) -> AIResponse:
        base = self.cfg.local_url.rstrip("/")
        if self.cfg.local_backend == "ollama":
            res = _http_post_json(
                f"{base}/api/chat",
                {
                    "model": self.cfg.local_model,
                    "stream": False,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                },
            )
            content = res.get("message", {}).get("content", "")
            return AIResponse(text=content.strip(), provider_name=f"local:{self.cfg.local_model}")

        res = _http_post_json(
            f"{base}/v1/chat/completions",
            {
                "model": self.cfg.local_model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            },
        )
        content = res["choices"][0]["message"]["content"]
        return AIResponse(text=content.strip(), provider_name=f"local:{self.cfg.local_model}")

    def plan_chat(
        self, user_message: str, available_tools: list[dict[str, Any]]
    ) -> AIResponse:
        tool_summary = json.dumps(
            [{"name": t["name"], "description": t["description"], "schema": t["inputSchema"]} for t in available_tools],
            ensure_ascii=False,
        )
        system_prompt = (
            "Sen OWLOS işletim sistemi ajanısın. Kullanıcının isteği bir sistem aracı gerektiriyorsa "
            'yalnızca şu JSON formatında yanıt ver: {"reply": "kısa Türkçe açıklama", "tool": "araç.adı", "arguments": {...}}. '
            f"Araç gerekmiyorsa düz Türkçe yanıt ver. Mevcut araçlar: {tool_summary}"
        )
        raw = self.complete(system_prompt, user_message)
        reply, tool_call = _extract_tool_json(raw.text)
        return AIResponse(text=reply, tool_call=tool_call, provider_name=raw.provider_name)

    def health_check(self) -> dict[str, Any]:
        return {
            "provider": self.name,
            "backend": self.cfg.local_backend,
            "url": self.cfg.local_url,
            "model": self.cfg.local_model,
            "ready": True,
        }
