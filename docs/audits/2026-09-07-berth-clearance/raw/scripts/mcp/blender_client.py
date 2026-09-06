"""Call the official Blender Lab MCP over stdio; no direct Blender socket commands.

Use --list for discovery or --request <json> containing tool and arguments.
The dedicated Blender addon process must already be running on loopback port 9876.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--list", action="store_true")
    mode.add_argument("--request", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    env = dict(os.environ)
    env.update(BLENDER_MCP_HOST="127.0.0.1", BLENDER_MCP_PORT="9876")
    server = StdioServerParameters(command=sys.executable, args=["-m", "blmcp"], env=env)
    async with stdio_client(server) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            if args.list:
                result = await session.list_tools()
            else:
                request = json.loads(args.request.read_text(encoding="utf-8-sig"))
                result = await session.call_tool(request["tool"], arguments=request.get("arguments", {}))
            payload = result.model_dump(mode="json", exclude_none=True)
            encoded = json.dumps(payload, indent=2, ensure_ascii=True)
            if args.output:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(encoded + "\n", encoding="utf-8")
            print(encoded)
            structured = payload.get("structuredContent", {})
            if payload.get("isError") or structured.get("status") == "error":
                return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
