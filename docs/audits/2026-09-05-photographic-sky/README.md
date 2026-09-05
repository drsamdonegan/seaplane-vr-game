# Photographic sky comparison

Retained one native Unreal MCP texture comparison. The new 8192 × 4096 photographic sky
replaces the oversized procedural cloud shapes. All three fresh game-renderer images were
inspected. The cove is mostly clear pale blue with little visible cloud detail; sun alignment,
the complete horizon and moving stereo still need review. This is not an accepted visual gate.
The pale water, rectangular seabed boundary, coarse foliage and cliff repetition remain.

The original source and CC0 provenance are in
`textures/external/polyhaven/kloppenheim_05_puresky/` at G commit 2cd13e7.
`scripts/game/apply_sky_texture_mcp.ps1` imports through native TextureTools, copies the
existing sky texture's sampling/compression settings, changes only `SkyTex`, and saves both
texture and material instance. The clean editor before/after inventory remains 300 actors.
Brightness 1.55, tint (0.93,0.99,1.16,1), scene lights, exposure and map bytes are unchanged.
No material graph or Blueprint changed, so no graph/Blueprint compilation was required.

| Saved item | SHA256 |
| --- | --- |
| `MI_Sky_Island.uasset` | `42fbf52c98692aad9357fc271edec91b78de9056320c4968e43491d838b50f58` |
| `T_Sky_Kloppenheim05.uasset` | `d6eee161d35f4ad6f015ce44bbe53c5a757cce9b43b913993748e7e6a3c350a4` |
| Unchanged `L_Island.umap` | `7ad26db25263392381d7155b7e6d8d90f6ba68ef08ad397d18ad37dfb8ad343f` |
| Fresh capture manifest | `088c893d261def646fdb69c6257c95c50fe83f58cfb81d1d2938074ffa88760e` |

Editor PID 5124 saved and closed normally. The capture transaction
`_capture-20260905-144315035` completed all three independent game processes, with matching
saved inputs and clean capture logs. Fresh editor PID 13520 then confirmed the new SkyTex
asset, brightness 1.55 and tint (0.93,0.99,1.16,1) through native MCP getters, and closed
normally. The three raw getter receipts extend the archive to 61 payloads. Full horizon,
sun alignment and moving stereo visual review remain pending.
The legacy diagnostic reports 18 failures; its missing identity and obsolete composition
rules prevent treating it as a complete product score. No thresholds were changed.

`archive-manifest.json` binds the retained raw MCP receipts, three PNGs, capture manifest
and process logs. The first MCP connection attempt was made before startup had completed;
it was refused without mutation, and discovery succeeded after the editor became ready.
