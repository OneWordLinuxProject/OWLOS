"""Unix Domain Socket JSON-RPC server for owl-mcpd."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from owl_common.ipc import JsonRpcUnixServer, RpcError, get_socket_path
from owl_mcpd.registry import AdapterRegistry


class OwlMcpdServer:
    """Hosts the WineHQ-like dynamic MCP translation daemon over Unix socket."""

    def __init__(
        self,
        socket_path: Path | None = None,
        registry: AdapterRegistry | None = None,
    ) -> None:
        self.socket_path = socket_path or get_socket_path("owl-mcpd")
        self.registry = registry or AdapterRegistry()
        self.rpc = JsonRpcUnixServer(self.socket_path)
        self._register_methods()

    def _register_methods(self) -> None:
        self.rpc.register("mcp.status", self._handle_status)
        self.rpc.register("tools/list", self._handle_list_tools)
        self.rpc.register("tools/translate", self._handle_translate)
        self.rpc.register("tools/call", self._handle_call)

    async def _handle_status(self, _params: dict[str, Any]) -> dict[str, Any]:
        return {
            "service": "owl-mcpd",
            "status": "running",
            "adapters": self.registry.list_adapters(),
        }

    async def _handle_list_tools(self, _params: dict[str, Any]) -> dict[str, Any]:
        return {"tools": self.registry.list_tools()}

    async def _handle_translate(self, params: dict[str, Any]) -> dict[str, Any]:
        name = params.get("name")
        arguments = params.get("arguments") or {}
        if not isinstance(name, str):
            raise RpcError(-32602, "Missing 'name' parameter")
        try:
            action = self.registry.translate(name, arguments)
        except (KeyError, ValueError, FileNotFoundError, NotADirectoryError) as exc:
            raise RpcError(-32602, str(exc)) from exc
        return {"action": action.to_dict()}

    async def _handle_call(self, params: dict[str, Any]) -> dict[str, Any]:
        name = params.get("name")
        arguments = params.get("arguments") or {}
        approved = bool(params.get("approved", False))
        if not isinstance(name, str):
            raise RpcError(-32602, "Missing 'name' parameter")
        try:
            action = self.registry.translate(name, arguments)
        except (KeyError, ValueError, FileNotFoundError, NotADirectoryError) as exc:
            raise RpcError(-32602, str(exc)) from exc
        return await self.registry.execute_action(action, approved=approved)

    async def start(self) -> None:
        await self.rpc.start()

    async def stop(self) -> None:
        await self.rpc.stop()

    async def serve_forever(self) -> None:
        await self.rpc.serve_forever()


def main() -> None:
    server = OwlMcpdServer()
    print(f"[owl-mcpd] Listening on {server.socket_path}", flush=True)
    try:
        asyncio.run(server.serve_forever())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
