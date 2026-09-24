# TwigContinuity01 — retained foliage refinement

2026-09-20. Parent a34a9500 (ShelfFairing01). **PROGRESS; NI-AAA remains active.**
The user's accepted cliffs, compact lagoon and barrel jetty are preserved. This revision
cleans up isolated branch fragments in the improved trees; it does not claim final AAA art.

## Visible result

The conspicuous twig floating in the upper-left sky of the matched close view is gone.
Several smaller slivers are also absent. Full leaf coverage, bark and broad canopy shape
remain. A thin upper-right twig remains; leaf-edge noise and overall LOD transitions are
still open. Only three samples from each native camera sequence were inspected.

Before:
![Original close foliage](aaa34-before-leaf-1-leaf_close.png)

After:
![Cleaned close foliage](aaa34-twig-leaf-1-leaf_close.png)

Current packaged island:
![Packaged aerial](packaged-whole_island.png)

[Native canopy camera motion](canopy-motion.webp): 44 sparse actual frames,
13.413s. Lossless export checks every frame's pixels and duration.
This is monoscopic editor camera movement, not full-rate gameplay or stereo footage.

## Source and native change

The separate CrownLOD01 source and all mature derivatives were inspected via Blender MCP.
Runtime trees do not come from the historical proxies in the whole-island source.
Native camera projection identified Crown_B01 instance9 / source triangle17149 as the
prominent offender. Surface proximity joins intersecting branch shells; a vertex-only
distance method was rejected. Conservative sampling removes77 isolated leaf-free groups,
249 near and231 far branch triangles per prototype, retaining every leaf/bark face.

18 source derivatives were saved, reopened, exported at4LODs and imported into separate
native copies. Counts are258427/9891/8116/8116. Every remaining source attribute is exact;
15,365,700 native triangle corners were verified:
position error0cm, UV error at most5.13100531e-08, packed-normal angle
at most0.388276degrees (existing1degree tolerance).
The two independent matchers agree; scalar/vector normal summaries differ by at most
0.000358degrees. An initial exact-summary comparison was corrected, not an import defect.

The initial A01/B04 pilot did not include the visible B01 offender and was restored before
full rollout. One CrownLOD01 orphan defined an outer bound: verification caught shrinkage;
adding1.03167724609375cm to positiveY bounds extension restores the original box/sphere.
Other copies use the same guarded original-envelope check. Screen sizes and native bounds
stay exact, so this cleanup does not intentionally shift culling or LOD selection.

Only18mesh bindings change across573 mature trees. All593 actor records otherwise match;
589 small plants,1162 total poses/custom roots,22 material graphs, body/build settings,
collision, current shore/water/Reflection10, jetty, home island and controls remain exact.
135 protected asset/config hashes and all7 unrelated edits pass. No C++/Blueprint changes.

## Persistence and package

Saved editor8372; fresh editor8044 reverified all18 new packages and
world scope. Both closed. Map SHA256 `391f9adf4249be0184aef6c4939fb8c3e8bf66385a0f96d649558710252ffc00`.
BuiltData `148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589` remains exact. Original source files and map rollback
are retained; each new source/native hash is in the [saved manifest](../../../../artifacts/islands/island_02/twig-continuity-v001/saved-manifest.json).

Both launcher selections point to `D:/SeaplaneVR-Builds/new-island-twig-continuity-1/archive/Windows`.
Previous ShelfFairing archive remains. Source/build/cook/IoStore/archive rechecks, runtime
startup contract, four requested camera poses and both launcher dry runs pass.
Package manifest SHA256 `6b265ddd5de1b73d9ebf84bb5299d95482402f793464f01a4ae3c7e0d9019943`.

600 stationary monoscopic frames per view at1600x900 D3D11/SM5 onRTX3070:
leaf_close 12.1262 ms, canopy_detail 10.6383 ms, whole_island 9.2037 ms, bowl_waterline 8.7951 ms. Close foliage still exceeds the 11.11ms budget even in this mono diagnostic;
optimization remains open. These observations are not an ABAB improvement measurement or90Hz headset test.
No flown arrival, docking, input, stereo or user visual approval is claimed. An initial
Windows file-open error delayed restoration of the prebuild FileOpenOrder logs; after
the packaged process exited, the same bounded restoration passed all7 exact hashes.

Evidence archive: 1457 raw entries, 102 images;
17 actually inspected. The manifest identifies each viewed image and hashes all
entries. Uninspected frames/camera-proof screenshots are retained without visual claims.

## Resume

Read [GAME-STATE](../../../goals/GAME-STATE.md), then
`artifacts/islands/island_02/twig-continuity-v001/AUTHORING.md`.
Do not recreate existing source/native destinations or repeat this accepted cleanup.
Next inspect the current packaged lagoon entrance/waterline against the exact references,
then make a bounded, cause-driven correction to the known arch-water band if identified.
Keep accepted cliffs and the latest tree/beach/shelf passes. Fine leaf/branch/LOD continuity,
angular shoreline stones and gravel uniformity, faint shelf variation, integrated moving
arrival and final user/headset review remain open. Reinspect actual pixels before choosing
the next art change; do not repeat unchanged historical water controls.
