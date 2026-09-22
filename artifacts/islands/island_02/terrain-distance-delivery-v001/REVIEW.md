# AAA136 — terrain distance detail integration

Previous turn classification: progress. AAA135 produced and reloaded a render-only
terrain copy with exact original LOD0/collision settings and a measured editor GPU
benefit. This stage integrates that qualified copy and verifies its playable delivery.

The first editor inspected the exact 625-actor AAA132 world before assigning the copy.
All five effective material overrides and every other observed world property remained
exact. Ten static collision sweeps cleared both directions through the 16m-wide,
8m-high arch corridor, the 60m turning square, offshore lane and berth approach.
The 4,644 sampled berth sweeps cleared both sides with two positive collision controls.
These checks establish static geometry clearance, not actual flight/taxi or dynamic
jetty contact acceptance.

Fresh overhead and shore views were opened. The compact cliff bowl, wooded rim,
turquoise shallows, tent and barrel jetty retain their appearance. The first shore
capture produced no file; its AutomationEditorTask reported done, and the next
overhead capture completed. A new shore capture was requested only after inspecting
both completed task handles and was then opened successfully. The first receipt is
retained as missing capture evidence, not claimed as a visual pass.

The editor also reported an engine BufferVisualization/CustomDepthWorldUnits
FDebugViewModePS SM5 compilation error during screenshot setup. No project material
was changed; normal lit captures rendered. Retain the warning and check the actual
cook/runtime results rather than declaring the entire editor log error-free.

The full goal remains active: visual reference matching, actual arrival/berthing,
stereo90Hz performance and final user AAA review are not established by these checks.

The pre-promotion preservation audit passed all 569 pins, earlier checkpoints, 31
external files and 19 unrelated files. The map was saved and reloaded, then verified
in fresh editor7012: exact 625-actor world with only the mesh binding changed, identical
material overrides and asset facts. Both editors closed cleanly. Map541c4605 and
BuiltData148e438f are the saved integration; original map6e835473 is retained as rollback.
Packaging, source/cook/archive verification and six-view runtime review passed. Both
launchers select the new terrain-distance-1 archive; shallow-colour-1 remains intact.

GPU median/p95 milliseconds: shore_float 6.9499/7.0328; lagoon_overhead 11.3019/11.4647; entrance_taxi 10.3578/10.4018; whole_island 10.0024/10.1346; waterline 10.2630/10.3199; home_water 12.6536/12.9659. These are fixed mono cameras, not stereo90Hz
or flown arrival. See package-timing-comparison.json for matched separate-run differences.

The first local timing-summary attempt used the Blender MCP Python environment, which
lacks Pillow. The already-installed system Python3.12/Pillow12.3 ran the unchanged
summarizer successfully; no runtime recapture or dependency installation was needed.
A shell-level stale LASTEXITCODE check also falsely labelled the completed log restore
as failed; its ALL_19_UNRELATED_FILES_EXACT receipt was checked before proceeding.
Neither issue is a game/build failure, and the failed attempts remain in the task log.
