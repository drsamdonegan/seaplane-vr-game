# Aircraft fittings — 8 September 2026

**Saved partial improvement, verified after reopening Unreal. The aircraft and environment remain below the requested AAA quality.** One of three visual cycles used.

Blender MCP authored shaped support beams, hull/float mounts, paired float legs and bracing, pylon flanges, propeller fasteners and a thin windscreen frame. Shared 4K textures add dark float, metal and wood finishes. Unreal MCP imported seventeen assets and changed thirteen render component assignments on the existing production aircraft. The nine red exterior parts remain unchanged.

Before:

![Previous fittings](before-boarding-close.png)

Saved and reopened:

![Saved fittings](boarding-close.png)

Mounts and bracing make the structure more coherent at boarding and pier distance. The framed windscreen and wooden propeller are clearer in close views. Some metal reads very dark, the distant propeller can read pale, and the overall aircraft silhouette and cockpit still look simplified. The unchanged saved pose leaves float surfaces partly submerged. No whole-aircraft AAA, moving stereo or performance acceptance is claimed.

## Verification

- Revised source: 13,772 triangles, 4,748 more than the old thirteen parts. All exports preserve prepared-source positions, triangle indices, UVs, custom normals and centimetre units exactly. No collapsed UV faces or atlas repairs. Source file reopens clean; the previous red source stays byte-identical.
- Native source/render oriented topology, winding, positions, UVs and rendered material roles pass. Positions and UVs match exactly; maximum normal component error is 0.0039371, below the unchanged 0.02 limit. The windscreen has separate existing glass and new opaque frame roles. See [decisions](DECISIONS.md) and [correspondence](native-correspondence.json).
- Three 4096×4096 textures: sRGB BC7 colour, linear BC7 ORM and BC5 tangent normal with green inversion. Opaque material compiles without errors. Shader statistics and static captures do not establish GPU or stereo cost. Tangent-vector correspondence remains unverified.
- Only thirteen mesh/material assignments differ in complete 335-actor observations. Explicit collision remains disabled on the render components; physical body, flight data, control pivots, cockpit, traversal and gangway observations remain unchanged. No C++ or Blueprint changes; no unchanged runtime test suite repeated.
- Fresh editor40460 verifies saved assets and scene with zero dirty packages. Total1,251 Content packages: seventeen additions and the changed map; all1,233 prior non-map bytes and six unrelated tracked edits are preserved. Map SHA256: `1a5befb783bf10af39c4c3de4a9312f1500879652cbae355da0c93a610e051f1`.

Six matched before/after held native views, three fresh views and two disposable CPU source views are retained. Camera and Game View are restored. Both Unreal editors exit normally; Blender1064 is stopped only after its saved source reopens clean. The [archive index](index.json) pins source, helper, raw MCP, process and image evidence.

Next diagnose the conspicuous hard-edged colour patches in the lagoon around the pier/aircraft. Inspect water material/depth inputs and surface geometry, then establish the cause with a bounded control before changing the solution. Preserve wave/provider parity and saved art. Fittings and red paint stay at1/3, pier at2/3, parked canopy/cliff campaigns stay closed. The [environment overview](../2026-09-07-environment-status.md) retains the wider gaps. Current combined packaging, full Sense journey, actual PSVR2/native90Hz and whole AAA acceptance remain open.
