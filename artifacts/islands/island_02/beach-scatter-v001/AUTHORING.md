# BeachScatter01

Working continuation of NI-AAA from f8c55c42. This is beach detail and a refreshed
static reflection, not whole-environment or gameplay acceptance. Read GAME-STATE first.

The current ShoreFinish source (90f27c6c...) supplies the unchanged terrain. Source.py
inspect reads that actual surface and all393 old pebble placements. Author replaces
those objects with1855 small varied stones, ray-fitted to sand at0.28–2.62m elevation,
normal Z>.935, excluding the central14m route and a6m radius around camp(14,234).
The deterministic seed is210919. Density follows beach height and broad irregular fields;
spacing is radius-aware. Every retained stone has vertices above and below the actual
sand surface. Four original rounded168-triangle pebble meshes are reused unchanged.
All6055 other source objects, mesh/UV/normal signatures and poses are preserved.
The saved/reopened source is DriftwoodCove_BeachScatter01.blend, SHA49d1bc07...;
placements3c190542.... Source.py verify_saved additionally checks every pose after a
fresh Blender load. Current tree AO/CrownLOD and jetty sources remain separate authorities.
The Blender stone preview material is approximate; runtime material.py owns final shading.

Serial native route ART_ROCK_PATCH_BEACH_SCATTER1_. Inspect current state before
PREPARE/APPLY. The four existing non-colliding pebble HISM components retain their
meshes and properties; only poses/counts/materials change. Source/native pose matching
uses the existing0.02cm/2e-5 HISM tolerances (actual position errors0 in this run).
An omitted expected instance digest stopped the first APPLY validation. Recovery recomputed
only the digest from already source-verified poses, then revalidated every world field;
there was no additional scene mutation. The regular selection path now includes it.

Material03 is retained: cream/chalk/warm limestone with occasional grey stones, scanned
limestone base and normal textures from CliffMaterialFinish_V4, world-aligned24cm grain,
normal strength.55. No original material or texture changes. Material01 was too white;
02 too cool; both remain unassigned. No generated imagery or new external assets.
Unreal compile errors were empty. Engine CustomDepthWorldUnits debug-view fallback is
pre-existing and distinct from these successfully compiled materials.

The moving review contains43 native samples at roughly3fps; only3/13/23/33/41 were
visually inspected. The lossless WebP preserves all pixels/timings. It is not full-rate
motion, physical walking, flight or headset proof. The client printed session-termination
202 after a successful completed/restored result; the capture was not repeated.

Performance run2 alternates original393 and candidate1855 stones four times,600frames
each, recording actual counts/materials/poses at each phase. Four HISM bindings and304
draws remain. Median basepass increases about.023/.025ms. Whole GPU deltas are negative
in run2 and mixed in run1; these noisy totals do not establish a speed improvement.
Run1's bindings=0 is a metadata initialization bug, superseded by run2's actual readback.
Round-trip HISM pose precision is explicitly checked before accepting restoration.
Neither editor run establishes standalone or stereo90Hz performance.

Offline lagoon reflection04 is rebaked at1024px per face, sea hidden, no per-frame capture.
The capture actor is removed. Only the copied water graph's cube pointer changes; all
enumerated graph fields/outputs and MI scalar/vector/texture parameters match the prior
LeafShade water. Explicit texture-pointer readback supplements the graph helper.
Water depth, physical sea, waves, opacity, renderer settings and home scene are preserved.
Static moving-actor/parallax limitations remain.

Saved map c1040de0b26006a6a8bb6b97f00790bd78791a7692773c809e45ef9113cc1bcb,
save owner4988, fresh verification23056. BuiltData148e438f... unchanged.
Rollback is JourneyBeforeBeachScatter.umap.rollback. LOAD_SAVED verifies exact saved
world, source/native poses, package hashes and material/cube scope. No C++/Blueprint changes.

Delivery is verified in new-island-beach-scatter-1, selected by both launchers. Full source,
cook and archive checks pass after the packaged review. Three 600-frame camera captures
at 1600x900 mono show the close beach, shoreline and lagoon. All six packaged images
were inspected. GPU medians are 3.4632 / 6.0426 / 10.6547 ms respectively on RTX 3070;
these stationary diagnostic views do not establish flown arrival or headset performance.
Normal explorer/aircraft/lowered-ramp startup passes. The prior playable archive remains.
Evidence retention contains 253 raw entries and 59 images, of which 21 were inspected.
All 340 other protected files and seven unrelated edits are preserved. Authoring and
game processes and MCP listeners were closed at the final ownership check.

Next art defect BEACH-FOOT-01 is the existing jagged, vertically stretched beach-to-cliff
contact strip visible behind the pebbles in the close/moving review. Diagnose the local
sand/rock transition with current source and actual native views; preserve accepted upper
cliff appearance and terrain collision. Do not repeat solved overall beach normals or
old stray-face repairs. Beach grass readability, arch-water strip, canopy readability,
played arrival, headset measurement and final user visual review remain open.
