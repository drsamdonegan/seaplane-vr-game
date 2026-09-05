# P1.D cycle 1 — dry rock roughness

Unreal MCP graph inspection confirmed that the red channel of `RockBaseA` (the base-colour
texture) drove Roughness through `RockRoughScale`. Dark painted cracks therefore became
glossy. The source in `tools/unreal_art/build_rock_ws.py` corroborates that connection.

The bounded [MCP recipe](../../../scripts/game/repair_rock_roughness_mcp.ps1) replaced only the
Roughness output with `RockDryRoughness`, currently 0.82 in
[surface tunables](../../../scripts/game/surface_tunables.json). It compiled and saved the
material and read back the connection/value. Original material bytes remain in
`backups/2026-09-05-p1d-surface/`. This matte value is a visual candidate, not a measured final
limestone material. No map, placement, exposure, base colour, normal or water value changed.

Three fresh game-renderer captures completed, and all three were inspected. The
[cove](renders/game/ue01-cove-from-water.png) and
[aerial](renders/game/ue03-aerial-into-cove.png) show the blue-white glossy crack highlights
removed. Retain this improvement. The cliffs remain too brown and repetitive; coarse foliage,
pale water and sky quality still fail the reference direction. G-VISUAL remains FAIL.

The capture manifest validates, but the standalone legacy look output contains only **54 of
55 required identities: 32 PASS / 22 FAIL**. Its missing identity is
`ue02-island-from-sea | saturation lives in the water [rule 5]`. The existing exact-catalogue
consumer must reject this as incomplete; no complete look-suite pass is claimed. All returned
rows were read, and the missing row was identified by comparison with the previous catalogue.
Image inspection, rather than this incomplete numeric output, establishes the roughness fix.
Fresh-editor graph readback subsequently passed in PID 18692: MP_Roughness still connects
to ScalarParameter_13 and the effective RockDryRoughness is 0.81999999. The connection
receipt is retained in the following [texture checkpoint](../2026-09-05-rock-textures/README.md).

The [archive manifest](archive-manifest.json) binds the MCP call records, result, three PNGs,
capture manifest/log and whole look output. Each payload was copied and verified byte-for-byte.
The sky checkpoint before this change is [preserved separately](../2026-09-05-sky-recovery/README.md).
