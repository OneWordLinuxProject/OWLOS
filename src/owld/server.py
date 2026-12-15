"""owld: Central AI daemon routing desktop requests through providers and owl-mcpd."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from owl_common.config import OwlConfig, load_config
from owl_common.ipc import JsonRpcUnixServer, RpcError, async_rpc_call, get_socket_path
from owl_common.security import RiskTier, classify_shell_command, requires_approval, requires_password
from owld.providers.factory import build_provider


class OwldServer:
    """Central OWLOS AI daemon listening on owld.sock."""

    def __init__(
        self,
        socket_path: Path | None = None,
        mcpd_socket_path: Path | None = None,
        config_path: Path | None = None,
    ) -> None:
        self.socket_path = socket_path or get_socket_path("owld")
        self.mcpd_socket_path = mcpd_socket_path or get_socket_path("owl-mcpd")
        self.config_path = config_path
        self.config: OwlConfig = load_config(self.config_path)
        self.provider = build_provider(self.config.provider)
        self.rpc = JsonRpcUnixServer(self.socket_path)
        self._register_methods()

    def _register_methods(self) -> None:
        self.rpc.register("owl.status", self._handle_status)
        self.rpc.register("owl.reload_config", self._handle_reload_config)
        self.rpc.register("owl.summarize_file", self._handle_summarize_file)
        self.rpc.register("owl.summarize_setting", self._handle_summarize_setting)
        self.rpc.register("owl.analyze_terminal_error", self._handle_analyze_terminal_error)
        self.rpc.register("owl.chat_plan", self._handle_chat_plan)
        self.rpc.register("owl.execute_approved_plan", self._handle_execute_approved)

    async def _handle_status(self, _params: dict[str, Any]) -> dict[str, Any]:
        mcpd_ok = False
        try:
            await async_rpc_call(self.mcpd_socket_path, "mcp.status", timeout=2.0)
            mcpd_ok = True
        except Exception:
            mcpd_ok = False
        return {
            "service": "owld",
            "status": "running",
            "provider": self.provider.health_check(),
            "preset": self.config.agent.preset,
            "mcpd_connected": mcpd_ok,
        }

    async def _handle_reload_config(self, _params: dict[str, Any]) -> dict[str, Any]:
        self.config = load_config(self.config_path)
        self.provider = build_provider(self.config.provider)
        return {"reloaded": True, "provider": self.provider.health_check()}

    async def _handle_summarize_file(self, params: dict[str, Any]) -> dict[str, Any]:
        file_path = params.get("path")
        if not isinstance(file_path, str) or not file_path.strip():
            raise RpcError(-32602, "Dosya yolu ('path') gerekli")

        read_resp = await async_rpc_call(
            self.mcpd_socket_path,
            "tools/call",
            {"name": "files.read_text", "arguments": {"path": file_path}, "approved": False},
        )
        file_info = read_resp.get("result", {})
        content = file_info.get("content", "")
        ai_res = await asyncio.to_thread(
            self.provider.complete,
            "ÖZETLE: Kullanıcının seçtiği belgeyi kısa, maddeli ve anlaşılır Türkçe ile özetle.",
            content,
        )
        return {
            "path": file_info.get("path", file_path),
            "name": file_info.get("name", Path(file_path).name),
            "truncated": bool(file_info.get("truncated", False)),
            "summary": ai_res.text,
            "provider": ai_res.provider_name,
        }

    async def _handle_summarize_setting(self, params: dict[str, Any]) -> dict[str, Any]:
        title = str(params.get("title", "")).strip()
        if not title:
            raise RpcError(-32602, "Ayar başlığı ('title') gerekli")
        ai_res = await asyncio.to_thread(
            self.provider.complete,
            "ÖZETLE: Kullanıcının şu an açık olan GNOME Ayarlar bölümünü kısa ve anlaşılır Türkçe ile özetle; ne işe yaradığını ve en sık kullanılan seçenekleri belirt.",
            f"GNOME Ayarlar Penceresi: {title}",
        )
        return {
            "title": title,
            "summary": ai_res.text,
            "provider": ai_res.provider_name,
        }

    async def _handle_analyze_terminal_error(self, params: dict[str, Any]) -> dict[str, Any]:
        command = str(params.get("command", "")).strip()
        exit_code = int(params.get("exit_code", 1))
        stderr = str(params.get("stderr", "")).strip()
        if not command:
            raise RpcError(-32602, "Başarısız komut ('command') gerekli")

        prompt = f"Komut: {command}\nÇıkış Kodu: {exit_code}\nHata Çıktısı:\n{stderr}"
        ai_res = await asyncio.to_thread(
            self.provider.complete,
            "TERMINAL_ERROR: Linux terminal hatasını kısa Türkçe ile açıkla ve varsa tek komutluk çözüm öner.",
            prompt,
        )
        suggested = ai_res.suggested_command
        risk_tier = classify_shell_command(suggested) if suggested else RiskTier.READ_ONLY
        return {
            "command": command,
            "exit_code": exit_code,
            "explanation": ai_res.text,
            "suggested_command": suggested,
            "risk_tier": risk_tier.value,
            "requires_approval": requires_approval(risk_tier) if suggested else False,
            "requires_password": requires_password(risk_tier) if suggested else False,
            "provider": ai_res.provider_name,
        }

    async def _handle_chat_plan(self, params: dict[str, Any]) -> dict[str, Any]:
        message = str(params.get("message", "")).strip()
        if not message:
            raise RpcError(-32602, "Boş mesaj gönderilemez")

        tools_resp = await async_rpc_call(self.mcpd_socket_path, "tools/list", {})
        tools = tools_resp.get("tools", [])
        ai_res = await asyncio.to_thread(self.provider.plan_chat, message, tools)

        if ai_res.tool_call is None:
            return {
                "reply": ai_res.text,
                "provider": ai_res.provider_name,
                "action": None,
                "auto_executed": False,
            }

        translated = await async_rpc_call(
            self.mcpd_socket_path,
            "tools/translate",
            {"name": ai_res.tool_call.name, "arguments": ai_res.tool_call.arguments},
        )
        action = translated["action"]

        # Tiered security: READ_ONLY runs automatically; MUTATING / SUDO_REQUIRED wait for approval
        if not action["requires_approval"]:
            exec_res = await async_rpc_call(
                self.mcpd_socket_path,
                "tools/call",
                {
                    "name": ai_res.tool_call.name,
                    "arguments": ai_res.tool_call.arguments,
                    "approved": False,
                },
            )
            return {
                "reply": ai_res.text,
                "provider": ai_res.provider_name,
                "action": action,
                "auto_executed": True,
                "execution": exec_res,
            }

        return {
            "reply": ai_res.text,
            "provider": ai_res.provider_name,
            "action": action,
            "auto_executed": False,
            "execution": None,
        }

    async def _handle_execute_approved(self, params: dict[str, Any]) -> dict[str, Any]:
        tool_name = params.get("tool_name")
        arguments = params.get("arguments") or {}
        approved = bool(params.get("approved", False))
        if not isinstance(tool_name, str):
            raise RpcError(-32602, "'tool_name' gerekli")
        return await async_rpc_call(
            self.mcpd_socket_path,
            "tools/call",
            {"name": tool_name, "arguments": arguments, "approved": approved},
        )

    async def start(self) -> None:
        await self.rpc.start()

    async def stop(self) -> None:
        await self.rpc.stop()

    async def serve_forever(self) -> None:
        await self.rpc.serve_forever()


def main() -> None:
    server = OwldServer()
    print(f"[owld] Listening on {server.socket_path} (provider={server.provider.name})", flush=True)
    try:
        asyncio.run(server.serve_forever())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
