import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx

from adapters.xeno import MAX_SCRIPT_BYTES, XenoBridge


class BridgeTests(unittest.TestCase):
    def test_observed_script_returns_value_and_cleans_reply(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            reply = Path(temp_dir) / "xeno_mcp_result_abcd.json"

            def accept(_bridge, pid, script):
                self.assertEqual(pid, 1234)
                self.assertIn('loadstring("return game.PlaceId")', script)
                self.assertIn('writefile("xeno_mcp_result_abcd.json"', script)
                reply.write_text(json.dumps({"nonce": "abcd", "ok": True,
                                             "value_type": "number", "value": 99}), encoding="utf-8")
                return {"ok": True}

            with patch.dict(os.environ, {"XENO_WORKSPACE": temp_dir}), patch(
                "adapters.xeno.secrets.token_hex", return_value="abcd"
            ), patch.object(XenoBridge, "execute_script", accept):
                result = XenoBridge().execute_observed(1234, "return game.PlaceId", timeout_seconds=0.2)

            self.assertTrue(result["ok"])
            self.assertTrue(result["execution_verified"])
            self.assertEqual(result["value"], 99)
            self.assertFalse(reply.exists())

    def test_observed_script_reports_luau_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            reply = Path(temp_dir) / "xeno_mcp_result_abcd.json"

            def accept(_bridge, _pid, _script):
                reply.write_text(json.dumps({"nonce": "abcd", "ok": False,
                                             "error": "unknown variable"}), encoding="utf-8")
                return {"ok": True}

            with patch.dict(os.environ, {"XENO_WORKSPACE": temp_dir}), patch(
                "adapters.xeno.secrets.token_hex", return_value="abcd"
            ), patch.object(XenoBridge, "execute_script", accept):
                result = XenoBridge().execute_observed(1234, "return missing", timeout_seconds=0.2)

            self.assertEqual(result["stage"], "luau_error")
            self.assertTrue(result["execution_verified"])
            self.assertIn("unknown variable", result["error"])

    def test_local_player_reply_round_trip(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            reply = Path(temp_dir) / "xeno_mcp_player_abcd.json"

            def accept(_bridge, pid, script):
                self.assertEqual(pid, 1234)
                self.assertIn('writefile("xeno_mcp_player_abcd.json"', script)
                reply.write_text(json.dumps({
                    "nonce": "abcd", "found": True, "username": "test_user",
                    "display_name": "Test User", "user_id": 42, "place_id": 99,
                }), encoding="utf-8")
                return {"ok": True}

            with patch.dict(os.environ, {"XENO_WORKSPACE": temp_dir}), patch(
                "adapters.xeno.secrets.token_hex", return_value="abcd"
            ), patch.object(XenoBridge, "execute_script", accept):
                result = XenoBridge().get_local_player(1234, timeout_seconds=0.2)

            self.assertTrue(result["ok"])
            self.assertEqual(result["username"], "test_user")
            self.assertFalse(reply.exists())

    def test_protocol_probe_uses_invalid_clients_header(self):
        seen = []

        def handler(request):
            seen.append(request)
            return httpx.Response(400, text="Clients header must be a JSON array")

        real_client = httpx.Client
        with patch("adapters.xeno.httpx.Client", side_effect=lambda **kwargs: real_client(transport=httpx.MockTransport(handler))):
            result = XenoBridge().check_protocol()

        self.assertTrue(result["compatible"])
        self.assertEqual(seen[0].headers["Clients"], "{}")
        self.assertEqual(seen[0].content, b"-- xeno MCP protocol probe")

    def test_sends_exact_protocol(self):
        bridge = XenoBridge()
        request_seen = []

        def handler(request):
            if request.method == "GET":
                return httpx.Response(200, text="Xeno Server is running properly\nXeno Version: v1.3.65\nRBXClients: 1\n")
            request_seen.append(request)
            return httpx.Response(200, text="ok")

        transport = httpx.MockTransport(handler)
        real_client = httpx.Client
        with patch.object(XenoBridge, "_check_pid", return_value=None), patch(
            "adapters.xeno.httpx.Client", side_effect=lambda **kwargs: real_client(transport=transport)
        ):
            result = bridge.execute_script(1234, 'print("hola")')

        self.assertTrue(result["ok"])
        self.assertFalse(result["execution_verified"])
        self.assertEqual(request_seen[0].url.path, "/o")
        self.assertEqual(request_seen[0].url.host, "localhost")
        self.assertEqual(request_seen[0].headers["Clients"], '["1234"]')
        self.assertEqual(request_seen[0].headers["Content-Type"], "text/plain")
        self.assertEqual(request_seen[0].content, b'print("hola")')

    def test_refuses_to_send_without_attached_client(self):
        bridge = XenoBridge()
        with patch.object(XenoBridge, "_check_pid", return_value=None), patch.object(
            XenoBridge, "server_info", return_value={"attached_clients": 0}
        ), patch("adapters.xeno.httpx.Client") as client_cls:
            result = bridge.execute_script(1234, "print(1)")
        self.assertFalse(result["ok"])
        self.assertEqual(result["stage"], "no_client_attached")
        client_cls.assert_not_called()

    def test_rejects_empty_and_oversized_scripts(self):
        with patch.object(XenoBridge, "_check_pid", return_value=None):
            self.assertFalse(XenoBridge().execute_script(1, "   ")["ok"])
            self.assertFalse(XenoBridge().execute_script(1, "x" * (MAX_SCRIPT_BYTES + 1))["ok"])

    def test_rejects_non_roblox_pid(self):
        with patch("adapters.xeno.psutil.Process") as process:
            process.return_value.name.return_value = "notepad.exe"
            result = XenoBridge().execute_script(1234, "print(1)")
        self.assertFalse(result["ok"])
        self.assertEqual(result["stage"], "validation")


if __name__ == "__main__":
    unittest.main()
