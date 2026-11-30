"""Check that a real MCP client can discover and call the local server."""

import asyncio
import json
import sys
import unittest
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class MCPTests(unittest.TestCase):
    def test_stdio_discovery_and_status(self):
        async def run():
            params = StdioServerParameters(
                command=sys.executable,
                args=[str(Path(__file__).with_name("mcp_server.py"))],
                cwd=str(Path(__file__).parent),
            )
            async with stdio_client(params) as (reader, writer):
                async with ClientSession(reader, writer) as session:
                    await session.initialize()
                    tools = await session.list_tools()
                    names = {tool.name for tool in tools.tools}
                    self.assertEqual(names, {"executor_status", "list_roblox_clients", "check_executor_protocol", "execute_luau", "execute_luau_observed", "get_local_player"})
                    result = await session.call_tool("executor_status")
                    self.assertFalse(result.isError)
                    payload = result.structuredContent or json.loads(result.content[0].text)
                    self.assertEqual(payload["endpoint"], "http://localhost:3110/o")

        asyncio.run(run())


if __name__ == "__main__":
    unittest.main()
