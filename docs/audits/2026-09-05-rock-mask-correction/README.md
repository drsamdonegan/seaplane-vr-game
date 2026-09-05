# P1.D cycle 3 — correct the vertex-mask meaning

The [independent FBX/source audit](../2026-09-05-island-vertex-alpha/README.md) proves that
current sector MASKS.A is sediment/sand, not cavity openness. M_Rock_Island instead used
`lerp(1, VertexColor.A, RockCavityAmount)^RockCavityCurve` to darken the base colour.
Dry plateau alpha is zero, so the default 0.85 amount heavily darkened exposed limestone.

The [native Unreal MCP recipe](../../../scripts/game/repair_rock_cavity_mcp.ps1) sets only
MI_Rock_Island.RockCavityAmount from 0.85000002 to the configured 0.0 and saves the instance.
This bypasses an incorrect channel interpretation; it does not fabricate an AO replacement.
The previous texture/normal set and matte roughness remain; map, exposure and geometry are
unchanged. A future proper cavity channel must be authored and imported with its material
contract before this multiplier can be enabled.

All three fresh game captures completed and were inspected. Pale sunlit limestone is visible
again, and cove contrast changes from 91.91:1 to 8.32:1. Retain this correction. Some rock
remains overly patterned and cool in shadow; the canopy, water, sky and plain props still
miss the requested quality. This ends the three rock cycles in this sweep; no L1 surface or
G-VISUAL acceptance is claimed.

The capture manifest passes. The whole raw look output was read: 36 PASS / 18 FAIL among
54 returned identities, with the same missing ue02 saturation-in-water identity. The complete
55-row gate remains unverified. The [archive manifest](archive-manifest.json) binds 21
byte-verified payloads: MCP receipts, three PNGs, capture manifest/logs and raw look results.
