"""OWLAI platform provider (waitlist + future subscription/credit code activation)."""

from __future__ import annotations

import re
from typing import Any

from owl_common.config import ProviderConfig
from owld.providers.base import AIProvider, AIResponse
from owld.providers.local import _extract_tool_json, _http_post_json


_OWL_CODE_RE = re.compile(r"^OWL-[A-Z0-9]{4}-[A-Z0-9]{4}$")


def is_valid_owlai_code(code: str) -> bool:
    return bool(_OWL_CODE_RE.match(code.strip().upper()))


class OWLAIProvider(AIProvider):
    """First-party OWLAI provider supporting waitlist mode and credit/subscription codes."""

    name = "owlai"

    def __init__(self, cfg: ProviderConfig) -> None:
        self.cfg = cfg

    def complete(self, system_prompt: str, user_prompt: str) -> AIResponse:
        code = self.cfg.owlai_access_code.strip().upper()
        if not code:
            email = self.cfg.owlai_waitlist_email.strip()
            waitlist_note = (
                f"Your waitlist registration ({email}) is saved."
                if email
                else "You can join the OWLAI waitlist in OWLOS Extension Preferences."
            )
            return AIResponse(
                text=(
                    f"OWLAI is currently in waitlist mode. {waitlist_note} "
                    "Once launched, enter your subscription or credit code (OWL-XXXX-XXXX) to activate."
                ),
                provider_name="owlai:waitlist",
            )
        if not is_valid_owlai_code(code):
            raise ValueError("Invalid OWLAI access code format (expected: OWL-XXXX-XXXX)")

        base = self.cfg.owlai_endpoint.rstrip("/")
        res = _http_post_json(
            f"{base}/chat/completions",
            {
                "model": "owlai-1",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            },
            headers={"Authorization": f"Bearer {code}"},
        )
        text = res["choices"][0]["message"]["content"]
        return AIResponse(text=text.strip(), provider_name="owlai:active")

    def plan_chat(
        self, user_message: str, available_tools: list[dict[str, Any]]
    ) -> AIResponse:
        raw = self.complete("You are the built-in OWLAI assistant for OWLOS.", user_message)
        reply, tool_call = _extract_tool_json(raw.text)
        return AIResponse(text=reply, tool_call=tool_call, provider_name=raw.provider_name)

    def health_check(self) -> dict[str, Any]:
        code = self.cfg.owlai_access_code.strip().upper()
        return {
            "provider": self.name,
            "mode": "active" if is_valid_owlai_code(code) else "waitlist",
            "waitlist_registered": bool(self.cfg.owlai_waitlist_email.strip()),
            "ready": True,
        }
