# Seaplane VR agent guidance

## Unreal Engine MCP

- The Unreal project is `unreal/SeaplaneVR/SeaplaneVR.uproject` and targets Unreal Engine 5.8.
- Epic's Unreal MCP server is project-configured at `http://127.0.0.1:8000/mcp`.
- The Unreal Editor must be open with this project loaded before using Unreal MCP tools.
- Unreal MCP runs editor work on the game thread. Never issue overlapping Unreal MCP calls; call tools serially.
- Tool-search mode is enabled. Start with `list_toolsets`, use `describe_toolset` for the relevant toolset, then invoke operations through `call_tool`.
- Inspect actors, assets, selections, and current editor state before mutating them.
- Keep editor mutations small and reviewable. Save modified assets explicitly, compile changed Blueprints, and report compile or save failures.
- After changing C++ code, build the appropriate editor target and run focused automation tests before broader tests.
- After adding or hot-reloading a toolset implementation, run `ModelContextProtocol.RefreshTools` and reconnect the MCP client. Adding a new C++ `UFUNCTION` tool requires an editor restart.
- Keep the MCP endpoint loopback-only. Do not expose port 8000 outside the local machine.

## Project orientation

Read `CLAUDE.md` first. This repository owns the production Blender source and Unreal runtime; `scripts/game` is the active pipeline. `docs/goals/GAME-PLAN.md`, `GAME-RUNBOOK.md` and `GAME-STATE.md` own the plan, execution order and current queue. The sibling Unity repository is retired and archived under `artifacts/retired-repositories`; preserved historical look tools live in `legacy/Seaplanes`. Do not run the retired `scripts/unity_bridge` world builders.
