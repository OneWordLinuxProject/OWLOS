"""BYOK (OpenAI, Gemini, Anthropic) and Subscription providers for owld."""

from __future__ import annotations

import json
from typing import Any

from owl_common.config import ProviderConfig
from owld.providers.base import AIProvider, AIResponse
from owld.providers.local import _extract_tool_json, _http_post_json


class BYOKProvider(AIProvider):
    """Bring-Your-Own-Key cloud provider supporting OpenAI, Gemini, and Anthropic."""

    name = "byok"

    def __init__(self, cfg: ProviderConfig) -> None:
        self.cfg = cfg

    def _ensure_key(self) -> str:
        key = self.cfg.byok_api_key.strip()
        if not key:
            raise ValueError("BYOK is selected but no API key is configured. Add one in OWLOS Extension Preferences.")
        return key

    def complete(self, system_prompt: str, user_prompt: str) -> AIResponse:
        key = self._ensure_key()
        vendor = self.cfg.byok_vendor.lower()
        model = self.cfg.byok_model

        if vendor == "gemini":
            base = self.cfg.byok_base_url.rstrip("/") or "https://generativelanguage.googleapis.com/v1beta"
            url = f"{base}/models/{model}:generateContent?key={key}"
            res = _http_post_json(
                url,
                {
                    "system_instruction": {"parts": [{"text": system_prompt}]},
                    "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                },
            )
            text = res["candidates"][0]["content"]["parts"][0]["text"]
            return AIResponse(text=text.strip(), provider_name=f"byok:gemini:{model}")

        if vendor == "anthropic":
            base = self.cfg.byok_base_url.rstrip("/") or "https://api.anthropic.com/v1"
            res = _http_post_json(
                f"{base}/messages",
                {
                    "model": model,
                    "max_tokens": 1024,
                    "system": system_prompt,
                    "messages": [{"role": "user", "content": user_prompt}],
                },
                headers={"x-api-key": key, "anthropic-version": "2023-06-01"},
            )
            text = res["content"][0]["text"]
            return AIResponse(text=text.strip(), provider_name=f"byok:anthropic:{model}")

        base = self.cfg.byok_base_url.rstrip("/") or "https://api.openai.com/v1"
        res = _http_post_json(
            f"{base}/chat/completions",
            {
                "model": model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            },
            headers={"Authorization": f"Bearer {key}"},
        )
        text = res["choices"][0]["message"]["content"]
        return AIResponse(text=text.strip(), provider_name=f"byok:{vendor}:{model}")

    def plan_chat(
        self, user_message: str, available_tools: list[dict[str, Any]]
    ) -> AIResponse:
        tool_summary = json.dumps(
            [{"name": t["name"], "description": t["description"], "schema": t["inputSchema"]} for t in available_tools],
            ensure_ascii=False,
        )
        system_prompt = (
            "You are the OWLOS system assistant. If the user's request requires a system tool, "
            'reply ONLY with JSON: {"reply": "short explanation", "tool": "tool.name", "arguments": {...}}. '
            f"Otherwise reply in plain text. Available tools: {tool_summary}"
        )
        raw = self.complete(system_prompt, user_message)
        reply, tool_call = _extract_tool_json(raw.text)
        return AIResponse(text=reply, tool_call=tool_call, provider_name=raw.provider_name)

    def health_check(self) -> dict[str, Any]:
        return {
            "provider": self.name,
            "vendor": self.cfg.byok_vendor,
            "model": self.cfg.byok_model,
            "ready": bool(self.cfg.byok_api_key.strip()),
        }


class SubscriptionProvider(AIProvider):
    """Hook for user-connected third-party AI subscriptions (OAuth/token)."""

    name = "subscription"

    def __init__(self, cfg: ProviderConfig) -> None:
        self.cfg = cfg

    def complete(self, system_prompt: str, user_prompt: str) -> AIResponse:
        if not self.cfg.subscription_token.strip():
            raise ValueError("Subscription token is not configured. Connect your account in OWLOS Extension Preferences.")
        proxy_cfg = ProviderConfig(
            kind="byok",
            byok_vendor="openai",
            byok_api_key=self.cfg.subscription_token,
            byok_model=self.cfg.byok_model,
            byok_base_url=self.cfg.byok_base_url,
        )
        res = BYOKProvider(proxy_cfg).complete(system_prompt, user_prompt)
        res.provider_name = f"subscription:{self.cfg.subscription_provider or 'connected'}"
        return res

    def plan_chat(
        self, user_message: str, available_tools: list[dict[str, Any]]
    ) -> AIResponse:
        raw = self.complete("You are the OWLOS system assistant.", user_message)
        reply, tool_call = _extract_tool_json(raw.text)
        return AIResponse(text=reply, tool_call=tool_call, provider_name=raw.provider_name)

    def health_check(self) -> dict[str, Any]:
        return {
            "provider": self.name,
            "ready": bool(self.cfg.subscription_token.strip()),
        }
