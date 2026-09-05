# Blender and Unreal MCP authoring

The user requested MCP for scene and asset changes. Runtime builds, automation and captures
remain in scripts/game. One owner serializes Unreal editor, game and MCP operations.

## Blender

Use the [official Blender Lab connector](https://projects.blender.org/lab/blender_mcp), reviewed
at commit `4309a39646e644261624bfcd2bca669b343b7621`. The setup pins MCP SDK 1.29.0 because
the connector's FastMCP import is incompatible with SDK 2.x. It uses an isolated Blender
profile under `.runtime_logs/blender-mcp-user`; the user's normal preferences stay separate.

```powershell
& scripts/mcp/Setup-BlenderMcp.ps1
& scripts/mcp/Start-BlenderMcp.ps1
& .runtime_logs/blender-mcp-venv/Scripts/python.exe scripts/mcp/blender_client.py --list --output gates/blender-tools.json
& .runtime_logs/blender-mcp-venv/Scripts/python.exe scripts/mcp/blender_client.py --request gates/request.json --output gates/result.json
```

Request example: `{"tool":"get_blendfile_summary_path_info","arguments":{}}`.
Discover tools and inspect the saved path, save status and objects before mutations.
`execute_blender_code` returns a JSON-serializable `result` dictionary. Execute reviewed
asset scripts with explicit arguments, then save through `bpy.ops.wm.save_as_mainfile`.
Use `read_homefile(use_empty=True, use_factory_startup=True)` to reset a dedicated asset scene;
`read_factory_settings` resets preferences and is deliberately blocked by the connector.
Background requests must finish synchronously. The client sends actual MCP initialize and
tools/call requests over stdio; the official server owns its loopback addon connection.

Port 9876 is loopback-only. Do not start a duplicate or kill an unrelated owner. Stop this
dedicated Blender process only after saving, using its recorded PID plus verified process
command/start time. The server source, environment, logs and transient evidence are regenerable.
Keep authored scripts, source pins and accepted evidence in versioned documentation.

## Unreal

Project: `unreal/SeaplaneVR/SeaplaneVR.uproject`; MCP: `http://127.0.0.1:8000/mcp`.
The full Unreal Editor must have this project loaded. A `-game` capture with MCP disabled
is not an editor MCP session. Preserve the owner in GAME-STATE and do not overlap calls.

```powershell
& unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1 -ListToolsets
& unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1 -DescribeToolset <observed-name>
& unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1 -Toolset <observed-name> -Tool <observed-operation> -ArgumentsJson '<reviewed-json>'
```

`call_tool` takes the bare operation name (for example `get_current_level`), even though
`describe_toolset` lists fully qualified names. ProgrammaticToolset's `execute_tool` takes
the fully qualified name. Call `get_execution_environment` and read its instructions first.

Inspect actors/assets/current map before changing them. Save assets explicitly and compile
changed Blueprints. C++ changes still require the editor target build and focused automation.
