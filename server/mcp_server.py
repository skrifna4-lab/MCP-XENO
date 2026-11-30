"""MCP bridge for a selected local Roblox executor."""

from __future__ import annotations

import argparse

from mcp.server.fastmcp import FastMCP

from adapters.loader import load_adapter


mcp = FastMCP("executor-local", instructions=(
    "Controla únicamente una sesión local de Roblox seleccionada por PID. "
    "Pide o identifica el PID antes de enviar código. "
    "Usa execute_luau_observed para recibir el primer valor o error de Luau; "
    "execute_luau solo confirma aceptación HTTP y no demuestra que el código haya finalizado."
))
adapter_name, bridge = load_adapter()


@mcp.tool()
def executor_status() -> dict:
    """Check the selected local executor adapter."""
    return {"adapter": adapter_name, **bridge.status()}


@mcp.tool()
def list_roblox_clients() -> list[dict]:
    """List local Roblox process IDs available for explicit selection."""
    return bridge.list_roblox_clients()


@mcp.tool()
def check_executor_protocol() -> dict:
    """Probe the selected executor's local protocol when supported."""
    check = getattr(bridge, "check_protocol", None)
    return check() if callable(check) else {"supported": False, "adapter": adapter_name}


@mcp.tool()
def execute_luau(pid: int, script: str) -> dict:
    """Send Luau to one explicitly selected local Roblox client."""
    return bridge.execute_script(pid, script)


@mcp.tool()
def execute_luau_observed(pid: int, script: str, timeout_seconds: float = 10.0) -> dict:
    """Execute Luau and wait for a nonce-bound value or error written by the client."""
    observed = getattr(bridge, "execute_observed", None)
    return observed(pid, script, timeout_seconds) if callable(observed) else {
        "ok": False, "supported": False, "adapter": adapter_name
    }


@mcp.tool()
def get_local_player(pid: int) -> dict:
    """Read LocalPlayer when the selected adapter supports a reply channel."""
    get_player = getattr(bridge, "get_local_player", None)
    return get_player(pid) if callable(get_player) else {"ok": False, "supported": False, "adapter": adapter_name}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Puente MCP local para un ejecutor Roblox")
    parser.add_argument("--transport", choices=("stdio", "streamable-http"), default="stdio")
    args = parser.parse_args()
    mcp.run(transport=args.transport)
