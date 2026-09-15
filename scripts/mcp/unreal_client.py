"""Serial client for the project-configured loopback Unreal MCP server.

Discover with --list, then use list_toolsets, describe_toolset and call_tool.
Never run this client concurrently with another Unreal MCP request.
"""
from __future__ import annotations
import argparse
import asyncio
import json
from pathlib import Path
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--list', action='store_true')
    mode.add_argument('--request', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    async with streamablehttp_client('http://127.0.0.1:8000/mcp') as (reader, writer, _):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            if args.list:
                result = await session.list_tools()
            else:
                request = json.loads(args.request.read_text(encoding='utf-8-sig'))
                result = await session.call_tool(request['tool'], arguments=request.get('arguments', {}))
            payload = result.model_dump(mode='json', exclude_none=True)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(payload, indent=2)+'\n', encoding='utf-8')
            print(json.dumps(payload, indent=2))
            return 1 if payload.get('isError') else 0

if __name__ == '__main__':
    raise SystemExit(asyncio.run(main()))
