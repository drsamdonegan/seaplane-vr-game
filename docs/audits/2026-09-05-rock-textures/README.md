# P1.D cycle 2 — limestone texture comparison

The four existing MI_Rock_Island base-colour/normal overrides now use the project's
T_Limestone_Reference_*_v2 texture assets. Native Unreal MCP saved and read back all four;
the [recipe](../../../scripts/game/apply_rock_textures_mcp.ps1) and surface tunables record
the exact paths. The parent roughness correction also survived a fresh editor process.

All three fresh captures completed and were inspected. The texture is less yellow and its
rock courses are clearer, so retain it as the next material baseline. The cliffs remain too
dark, the canopy is brown, water is pale and the exposed seabed has a rectangular edge.
These images remain far below the requested quality. G-VISUAL does not pass.

The raw legacy grader returns 54/55 identities: 35 PASS, 19 FAIL; its ue02
`saturation lives in the water [rule 5]` identity is still missing. This incomplete diagnostic
does not replace the complete look gate. The capture manifest itself passes validation.

The [archive](archive-manifest.json) binds 31 byte-verified payloads, including all three
PNGs, native MCP receipts, raw capture logs and the complete returned grade rows.
No map, lighting, exposure or geometry changed in this cycle.
