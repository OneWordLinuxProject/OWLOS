"""Lightweight newline-delimited JSON-RPC 2.0 over 0600 Unix Domain Sockets."""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
import socket
from typing import Any, Awaitable, Callable


RpcHandler = Callable[[dict[str, Any]], Awaitable[Any]]


def get_runtime_dir() -> Path:
    """Return private per-user runtime directory (0700) for OWL sockets."""
    env_dir = os.environ.get("OWL_RUNTIME_DIR")
    if env_dir:
        runtime = Path(env_dir)
    else:
        xdg = os.environ.get("XDG_RUNTIME_DIR")
        if xdg:
            runtime = Path(xdg) / "owl"
        else:
            runtime = Path(f"/tmp/owl-{os.getuid()}")
    runtime.mkdir(parents=True, exist_ok=True)
    os.chmod(runtime, 0o700)
    return runtime


def get_socket_path(service_name: str) -> Path:
    return get_runtime_dir() / f"{service_name}.sock"


class RpcError(RuntimeError):
    """Raised when a remote JSON-RPC call returns an error object."""

    def __init__(self, code: int, message: str, data: Any = None) -> None:
        super().__init__(f"RPC error {code}: {message}")
        self.code = code
        self.message = message
        self.data = data


class JsonRpcUnixServer:
    """Async Unix Domain Socket JSON-RPC 2.0 server."""

    def __init__(self, socket_path: Path) -> None:
        self.socket_path = socket_path
        self._methods: dict[str, RpcHandler] = {}
        self._server: asyncio.AbstractServer | None = None

    def register(self, method: str, handler: RpcHandler) -> None:
        self._methods[method] = handler

    async def start(self) -> None:
        self.socket_path.parent.mkdir(parents=True, exist_ok=True)
        if self.socket_path.exists():
            self.socket_path.unlink()
        self._server = await asyncio.start_unix_server(
            self._handle_client, path=str(self.socket_path)
        )
        os.chmod(self.socket_path, 0o600)

    async def stop(self) -> None:
        if self._server is not None:
            self._server.close()
            await self._server.wait_closed()
            self._server = None
        if self.socket_path.exists():
            self.socket_path.unlink()

    async def serve_forever(self) -> None:
        await self.start()
        assert self._server is not None
        async with self._server:
            await self._server.serve_forever()

    async def _handle_client(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        try:
            while True:
                line = await reader.readline()
                if not line:
                    break
                response = await self._dispatch(line)
                writer.write((json.dumps(response, ensure_ascii=False) + "\n").encode("utf-8"))
                await writer.drain()
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass

    async def _dispatch(self, raw_line: bytes) -> dict[str, Any]:
        req_id: Any = None
        try:
            payload = json.loads(raw_line.decode("utf-8"))
            req_id = payload.get("id")
            method = payload.get("method")
            params = payload.get("params") or {}
            if not isinstance(method, str) or method not in self._methods:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Method not found: {method}"},
                }
            result = await self._methods[method](params)
            return {"jsonrpc": "2.0", "id": req_id, "result": result}
        except RpcError as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": exc.code, "message": exc.message, "data": exc.data},
            }
        except Exception as exc:  # pragma: no cover - defensive boundary
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32000, "message": str(exc)},
            }


async def async_rpc_call(
    socket_path: Path,
    method: str,
    params: dict[str, Any] | None = None,
    timeout: float = 30.0,
) -> Any:
    """Send a single JSON-RPC 2.0 request over a Unix Domain Socket asynchronously."""
    reader, writer = await asyncio.wait_for(
        asyncio.open_unix_connection(str(socket_path)), timeout=timeout
    )
    try:
        request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params or {},
        }
        writer.write((json.dumps(request, ensure_ascii=False) + "\n").encode("utf-8"))
        await writer.drain()
        raw = await asyncio.wait_for(reader.readline(), timeout=timeout)
        if not raw:
            raise RpcError(-32001, "Empty response from daemon")
        resp = json.loads(raw.decode("utf-8"))
        if "error" in resp:
            err = resp["error"]
            raise RpcError(err.get("code", -32000), err.get("message", "Unknown error"), err.get("data"))
        return resp.get("result")
    finally:
        writer.close()
        try:
            await writer.wait_closed()
        except Exception:
            pass


def rpc_call(
    socket_path: Path,
    method: str,
    params: dict[str, Any] | None = None,
    timeout: float = 30.0,
) -> Any:
    """Synchronous JSON-RPC 2.0 call over Unix Domain Socket (safe for GTK4 threads/CLI)."""
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        sock.connect(str(socket_path))
        request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params or {},
        }
        sock.sendall((json.dumps(request, ensure_ascii=False) + "\n").encode("utf-8"))
        chunks: list[bytes] = []
        while True:
            data = sock.recv(65536)
            if not data:
                break
            chunks.append(data)
            if b"\n" in data:
                break
    raw = b"".join(chunks).split(b"\n", 1)[0]
    if not raw:
        raise RpcError(-32001, "Empty response from daemon")
    resp = json.loads(raw.decode("utf-8"))
    if "error" in resp:
        err = resp["error"]
        raise RpcError(err.get("code", -32000), err.get("message", "Unknown error"), err.get("data"))
    return resp.get("result")
