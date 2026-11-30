"""Small, local-only adapter for Xeno's observed HTTP script endpoint."""

from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import socket
import time
from dataclasses import dataclass
from pathlib import Path

import httpx
import psutil


MAX_SCRIPT_BYTES = 128 * 1024
ROBLOX_PROCESS_NAME = "robloxplayerbeta.exe"


@dataclass(frozen=True)
class XenoBridge:
    port: int = 3110
    path: str = "/o"

    def __post_init__(self) -> None:
        if not isinstance(self.port, int) or isinstance(self.port, bool) or not 1 <= self.port <= 65535:
            raise ValueError("XENO_PORT debe estar entre 1 y 65535")
        if not self.path.startswith("/") or any(c not in "/_-.abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789" for c in self.path):
            raise ValueError("XENO_PATH debe ser una ruta local sencilla, por ejemplo /o")

    @classmethod
    def from_environment(cls) -> "XenoBridge":
        return cls(port=int(os.getenv("XENO_PORT", "3110")), path=os.getenv("XENO_PATH", "/o"))

    @property
    def endpoint(self) -> str:
        return f"http://localhost:{self.port}{self.path}"

    def status(self) -> dict:
        try:
            with socket.create_connection(("localhost", self.port), timeout=0.75):
                reachable = True
        except OSError:
            reachable = False
        info = self.server_info() if reachable else {}
        return {
            "endpoint": self.endpoint,
            "xeno_port_reachable": reachable,
            "xeno_version": info.get("version"),
            "xeno_attached_client_count": info.get("attached_clients"),
            "roblox_processes": self.list_roblox_clients(),
            "note": "RBXClients indica los clientes adjuntados; la lista de procesos Roblox no demuestra adjunción.",
        }

    def server_info(self) -> dict:
        try:
            with httpx.Client(timeout=2.0, trust_env=False) as client:
                response = client.get(f"http://localhost:{self.port}/")
        except httpx.RequestError:
            return {}
        if response.status_code != 200 or not response.text.startswith("Xeno Server is running properly"):
            return {}
        version = re.search(r"^Xeno Version:\s*(\S+)", response.text, re.MULTILINE)
        clients = re.search(r"^RBXClients:\s*(\d+)", response.text, re.MULTILINE)
        return {
            "version": version.group(1) if version else None,
            "attached_clients": int(clients.group(1)) if clients else None,
        }

    def check_protocol(self) -> dict:
        """Probe Xeno's request validation without sending executable Lua."""
        try:
            with httpx.Client(timeout=3.0, trust_env=False) as client:
                response = client.post(
                    self.endpoint,
                    headers={"Content-Type": "text/plain", "Clients": "{}"},
                    content=b"-- xeno MCP protocol probe",
                )
        except httpx.RequestError as exc:
            return {
                "compatible": False,
                "endpoint": self.endpoint,
                "error": f"No se pudo contactar Xeno: {type(exc).__name__}.",
            }
        return {
            "compatible": response.status_code == 400
            and "Clients header must be a JSON array" in response.text,
            "endpoint": self.endpoint,
            "http_status": response.status_code,
            "response": response.text[:2048],
            "note": "Coincide con la validación observada en Xeno 1.3.65; no prueba la ejecución dentro de Roblox.",
        }

    @staticmethod
    def list_roblox_clients() -> list[dict]:
        clients = []
        for proc in psutil.process_iter(["pid", "name"]):
            try:
                if (proc.info.get("name") or "").lower() == ROBLOX_PROCESS_NAME:
                    clients.append({"pid": proc.info["pid"], "name": proc.info["name"]})
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                continue
        return sorted(clients, key=lambda item: item["pid"])

    @staticmethod
    def _check_pid(pid: int) -> str | None:
        if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0 or pid > 2**31 - 1:
            return "El PID debe ser un entero positivo de 32 bits."
        try:
            process_name = psutil.Process(pid).name()
        except (psutil.NoSuchProcess, psutil.AccessDenied) as exc:
            return f"No se puede verificar el proceso {pid}: {type(exc).__name__}."
        if process_name.lower() != ROBLOX_PROCESS_NAME:
            return f"El PID {pid} pertenece a {process_name}, no a RobloxPlayerBeta.exe."
        return None

    def execute_script(self, pid: int, script: str) -> dict:
        """Send Lua to one explicitly selected local Roblox client via Xeno."""
        pid_error = self._check_pid(pid)
        if pid_error:
            return {"ok": False, "stage": "validation", "error": pid_error}
        if not isinstance(script, str) or not script.strip():
            return {"ok": False, "stage": "validation", "error": "El script está vacío."}
        payload = script.encode("utf-8")
        if len(payload) > MAX_SCRIPT_BYTES:
            return {"ok": False, "stage": "validation", "error": f"El script supera {MAX_SCRIPT_BYTES} bytes."}

        if self.server_info().get("attached_clients") == 0:
            return {
                "ok": False,
                "stage": "no_client_attached",
                "pid": pid,
                "error": "Xeno informa RBXClients: 0. Adjunta Roblox en Xeno antes de enviar el script.",
            }

        digest = hashlib.sha256(payload).hexdigest()
        try:
            with httpx.Client(timeout=10.0, trust_env=False) as client:
                response = client.post(
                    self.endpoint,
                    headers={"Content-Type": "text/plain", "Clients": json.dumps([str(pid)])},
                    content=payload,
                )
        except httpx.RequestError as exc:
            return {
                "ok": False,
                "stage": "transport",
                "endpoint": self.endpoint,
                "error": f"No se pudo contactar Xeno: {type(exc).__name__}.",
            }

        accepted = 200 <= response.status_code < 300
        return {
            "ok": accepted,
            "stage": "accepted_by_xeno" if accepted else "rejected_by_xeno",
            "pid": pid,
            "http_status": response.status_code,
            "response": response.text[:2048],
            "script_sha256": digest,
            "execution_verified": False,
            "note": "Xeno confirma recepción/programación; esta API no devuelve el resultado de Lua dentro de Roblox.",
        }

    def get_local_player(self, pid: int, timeout_seconds: float = 8.0) -> dict:
        """Query LocalPlayer through Xeno and read a nonce-bound workspace reply."""
        workspace = Path(os.getenv("XENO_WORKSPACE", str(Path(os.environ["LOCALAPPDATA"]) / "Xeno" / "workspace")))
        nonce = secrets.token_hex(16)
        filename = f"xeno_mcp_player_{nonce}.json"
        reply_path = workspace / filename
        script = (
            'local player = game:GetService("Players").LocalPlayer\n'
            f'local result = {{nonce = "{nonce}", found = player ~= nil}}\n'
            'if player then\n'
            '  result.username = player.Name\n'
            '  result.display_name = player.DisplayName\n'
            '  result.user_id = player.UserId\n'
            '  result.place_id = game.PlaceId\n'
            'end\n'
            f'writefile("{filename}", game:GetService("HttpService"):JSONEncode(result))\n'
        )
        sent = self.execute_script(pid, script)
        if not sent["ok"]:
            return {"ok": False, "stage": "send", "details": sent}

        data = self._read_nonce_reply(reply_path, nonce, timeout_seconds)
        if data is not None:
            if not data.get("found"):
                return {"ok": False, "stage": "lua", "error": "LocalPlayer aún no está disponible.", "pid": pid}
            return {
                "ok": True,
                "pid": pid,
                "username": data.get("username"),
                "display_name": data.get("display_name"),
                "user_id": data.get("user_id"),
                "place_id": data.get("place_id"),
                "source": "Roblox LocalPlayer via Xeno writefile",
            }
        return {
            "ok": False,
            "stage": "reply_timeout",
            "pid": pid,
            "error": "Xeno aceptó el script, pero no apareció la respuesta en workspace. Comprueba que el cliente esté adjuntado y que writefile funcione.",
        }

    @staticmethod
    def _read_nonce_reply(reply_path: Path, nonce: str, timeout_seconds: float) -> dict | None:
        deadline = time.monotonic() + max(0.1, min(float(timeout_seconds), 30.0))
        try:
            while time.monotonic() < deadline:
                try:
                    if reply_path.is_file() and reply_path.stat().st_size <= 4096:
                        data = json.loads(reply_path.read_text(encoding="utf-8"))
                        if data.get("nonce") == nonce:
                            return data
                except (OSError, UnicodeError, json.JSONDecodeError):
                    pass  # The executor may still be writing the reply.
                time.sleep(0.1)
        finally:
            try:
                reply_path.unlink(missing_ok=True)
            except OSError:
                pass
        return None

    def execute_observed(self, pid: int, code: str, timeout_seconds: float = 10.0) -> dict:
        """Run Luau and return its first value or error through a nonce-bound workspace reply."""
        if not isinstance(code, str) or not code.strip():
            return {"ok": False, "stage": "validation", "error": "El código Luau está vacío."}
        workspace = Path(os.getenv("XENO_WORKSPACE", str(Path(os.environ["LOCALAPPDATA"]) / "Xeno" / "workspace")))
        nonce = secrets.token_hex(16)
        filename = f"xeno_mcp_result_{nonce}.json"
        reply_path = workspace / filename
        source = json.dumps(code, ensure_ascii=False)
        script = (
            'local HttpService = game:GetService("HttpService")\n'
            f'local packet = {{nonce = "{nonce}"}}\n'
            f'local fn, compileError = loadstring({source})\n'
            'if not fn then\n'
            '  packet.ok = false; packet.error = tostring(compileError):sub(1, 2048)\n'
            'else\n'
            '  local ok, value = pcall(fn)\n'
            '  packet.ok = ok\n'
            '  if ok then\n'
            '    local kind = typeof(value)\n'
            '    packet.value_type = kind\n'
            '    if kind == "Instance" then packet.value = value:GetFullName()\n'
            '    elseif kind == "string" then packet.value = value:sub(1, 2048)\n'
            '    elseif kind == "number" and (value ~= value or value == math.huge or value == -math.huge) then packet.value = tostring(value)\n'
            '    elseif kind == "boolean" or kind == "number" then packet.value = value\n'
            '    elseif kind == "nil" then packet.value = "nil"\n'
            '    else packet.value = tostring(value):sub(1, 2048) end\n'
            '  else packet.error = tostring(value):sub(1, 2048) end\n'
            'end\n'
            f'writefile("{filename}", HttpService:JSONEncode(packet))\n'
        )
        sent = self.execute_script(pid, script)
        if not sent["ok"]:
            return {"ok": False, "stage": "send", "details": sent}
        data = self._read_nonce_reply(reply_path, nonce, timeout_seconds)
        if data is None:
            return {"ok": False, "stage": "reply_timeout", "pid": pid,
                    "execution_verified": False,
                    "error": "Xeno aceptó el script, pero no hubo respuesta. Revisa writefile, el cliente adjunto o aumenta timeout_seconds."}
        succeeded = data.get("ok") is True
        return {"ok": succeeded, "stage": "luau_completed" if succeeded else "luau_error",
                "pid": pid, "execution_verified": True, "value": data.get("value"),
                "value_type": data.get("value_type"), "error": data.get("error")}


def create_adapter() -> XenoBridge:
    return XenoBridge.from_environment()
