# Shoreline surface refinement — source4

2026-09-18. Continued `c6a42b31a796e741466acbae1824d32672a22937`; **PROGRESS**.
The saved working island retains all 822 plants (589 bulky originals were replaced previously).
NI-AAA remains active. No final visual approval, new playable package or performance acceptance is claimed.

## Actual visual decision

Obvious triangular breaks at the inner feet are greatly reduced in matched inner/foot Unreal views; connected forms retained. Outer change is subtle; compact wooded lagoon composition preserved.

Both source clays and the original photo 1 / compact photo 6 references were inspected.
Fresh native source3 inner/outer/foot baselines were captured in the same editor as the source4 candidate.
The candidate was judged with matching depth: inner, outer, foot, overhead and home views all inspected.
Retain the refinement as a working revision. It reduces SF3-V1 locally; it does not resolve the whole cliff environment.

![Before, inner foot](before-foot.png)
![After, inner foot](water-foot.png)

**Next:** From retained source 4 / map 04, inspect one representative inner-cliff panel against original photos 2 and 3 and compact photo 6. Author varied fracture faces and broken ledge terminations to interrupt long repeated beds; judge the geological forms in clay and actual native views before extending. Preserve useful shoreline feet, all 822 plants, the real arch and route envelopes. Do not spend the next pass merely smoothing another small underwater strip.

N70-V1 remains the dominant gap: oversized repeated beds/lips and too little fractured rock structure.
SF3-V2 plain exterior and deeper angular shelf persist. N70-V3 local roots among 233 retained plants, N70-V5 beach,
jetty/camp, lighting, movement, cost and current packaged delivery remain unfinished. Avoid another minor smoothing pass
at the expense of the larger reference mismatch. The two rejected scattered-rock layouts remain rejected; see the prior
[connected-foot audit](../2026-09-18-local-shore-foot/README.md).

## Source, native and scope

Source `artifacts/islands/island_02/shore-foot-v004/DriftwoodCove_ShoreFoot.blend`, SHA256
`b195f9a529196b545be79ea117f4686bbb6f77106b96115e62ae8af7653224c8`, 331,332,078 bytes, saved and reopened.
Map `/Game/SeaplaneVR/Islands/Island02/ShoreFoot_V4Trial/L_Island02ShoreFoot04`, SHA256 `cf0d660458ff8a5b7bfeeaa09a5c6594356a0a469bc73361fe3c4fac0feb0762`.
Nine new packages are recorded in `study-manifest.json`: mesh, four unused importer materials,
three copied water assets and the map. Prior terrain materials remain assigned.

One conforming Loop subdivision of the 15,384 affected source 3 rock faces adds 22,621 vertices and 45,242 triangles (2.78%).
Total: 835,181 vertices / 1,670,318 triangles. The 7,035 moved original vertices shift at most 0.182530 m; edge samples at most 0.176022 m.
All 910 patch boundary vertices remain exact; no boundary edge is split. The 486 strong crease edges above 70 degrees are retained.
All 1,609,692 unselected triangles, their vertex positions/UV/corner normals, material roles and 822 plants remain exact.
Independent whole-mesh checks find two faces per edge and unchanged global boundaries. This does not prove absence
of all self-intersections. No child face reversed against its source parent. Minimum child area: 0.000593458 m².
Normals are derived from the refined surface and clamped to the unchanged 8-degree gate; maximum 8.00000269 degrees.
No global smoothing, shader concealment or whole-island subdivision.

FBX SHA256 `0c050ecd8920c370443495fa951f0627828e5057ecfaa7465872c3bc896bcd58`, 155,108,380 bytes.
All 1,670,318 native triangle positions/material roles and 5,010,954 corner UVs match after the V flip;
maximum normal error: 0.386294411 degrees, no invalid normals. All 30 contacts pass (27 hits / 3 clear arch samples), maximum error 0.000382280 cm.
All 19 depth samples and 7 static route sweeps clear. These are sampled static controls, not played arrival or exhaustive collision proof.
Only the terrain mesh and declared sea material bindings change in the working map. Whole-world Save As/reopen matches.
Separate saved-map review reopens and captures inspected overhead/foot images in the same editor, not a cold restart.

## Water and preservation

Matching 1024 R8 atlas, 500 m square, 48.828125 cm spacing. SHA256
`db185f9a711f17d3905b366f5f3c724fa8cf6e1f8adf4bbf95a0547c8dad988d`.
Only 73 R8 pixels change, all within the authored patches plus a 3 m filter margin. Largest filtered depth transition: 2.5736 m
at native [109.619, 152.666] m: direct source rays hit 4.455 m before and 13.509 m after, with no upward hit.
The local shelf coverage sampled by a vertical ray changes despite small lateral fairing; this is not a global depth shift.
The new atlas follows the actual new source geometry. No evident new optical regression in the inspected candidate views.

Only the copied atlas sample differs from source3's water graph; parameters/waves/settings/home branch exact.
Three copied assets save and project-material compile errors are empty. Home shows no evident atlas spill;
aircraft/branch resource readiness differs between captures, so no pixel-identity claim. Package and world preservation
are checked separately. Existing engine CustomDepthWorldUnits D3D11 SM5 X8000 and large-collision export diagnostics,
if present in logs, are not represented as clean engine/performance results. Editor array-extraction CPU-access warnings
do not constitute a cooked-build extraction test; this work only reads those arrays in the editor.

Blender PID 15100 restored C26 and closed before Unreal PID 8956 became sole owner. Unreal restored the exact canonical world and
closed; fresh final inventory has no authoring/game process or listener on ports 8000/9876. Source 3 / map 03, all older saved sources,
native baselines, public selectors and seven unrelated tracked edits remain exact. Read-only camera/collision queries
retain complete scene checks; package hashes are verified around mutations and on save/close, avoiding repeated identical
full-content reads per image. Actual query acceptance thresholds and normal gates remain unchanged.

No C++ or Blueprint change. Python compilation, scoped diff checks and LFS payload verification accompany the commit.
`manifest.json` inventories the scoped sources/assets and hash-verified `raw.zip` with both control directories and native
receipts. All heavy files are D-backed. Public package remains `lagoon-ripples1-1`; no cook/played/headset/cost claim.
