# EF9 — fuller island canopy, 2026-09-07

Unreal MCP saved larger, varied crowns across the existing 21 canopy groups and
18,367 trees. Median tree height rises from 4.71 m to 8.70 m; the new range is
4.87–13.07 m. Four matching Game View captures show a more continuous forest
and a stronger cliff-top silhouette. One visual cycle was used.

Only instance scale changes. Every EF7 root position and rotation, all tree meshes,
materials, automatic four-LOD settings, 2,200 m culling, and collision properties
remain fixed. Beach/coastal trees, EF8 daylight and all other scene fields are
unchanged. Existing assets were reused; no Blender asset edit was needed here.

All-LOD bounds transformed through native Unreal poses remain outside the existing
dock approach and departure prisms. This conservative visual-clearance check is
not a flight test or a native collision-query pass. The render-only trees still
have no collision. Wider crowns may select more detailed LODs and increase GPU
cost despite unchanged mesh triangle counts; stereo performance remains unmeasured.

Fresh editor 31860 matches all 313 saved actor observations and the native mesh,
LOD and cull facts. Only the production map changes among 1,161 Content packages;
the other 1,160 and six unrelated tracked files remain byte-identical. All three
owned editors closed cleanly. No C++ changed or unchanged runtime suite repeated.

`final/` contains the fresh beach, pier, aerial and exterior views. The additional
`canopy-close.png` shows the remaining coarse polygon clusters clearly. Coverage
improves, but the tree assets themselves remain below AAA quality. Better pine
geometry and foliage detail are next, followed by shoreline/scene dressing.

The first capture set accidentally retained editor decorations. It is archived
separately and excluded from the visual comparison. Game View was then explicitly
enabled and verified before the reviewed captures, and restored afterward.

`verification.json`, package manifests, the pinned baseline and `raw.zip` retain
the evidence. The complete PSVR2/Sense journey, current package, AAA approval and
native 90 Hz remain open. Earlier parked pine-authoring and water cycles stay capped.
