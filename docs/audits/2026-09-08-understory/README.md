# Low shrubs and ferns — 8 September 2026

The first native trial adds 24 small shrubs around three shoreline rock patches and
56 ferns beneath the saved grove. Eight HISM groups preserve all existing actors,
terrain, routes, collision, grass and tree policies. Close views gain individual leaves,
stems and fronds; this is a small environment improvement, not AAA acceptance.

## Source

[Shrub 04](https://polyhaven.com/a/shrub_04) by Rico Cilliers and
[Fern 02](https://polyhaven.com/a/fern_02) by Rico Cilliers/Rob Tuytel are
[CC0](https://polyhaven.com/license). Publisher metadata, download sizes, MD5 and
local SHA256 are retained. Blender MCP inspects both complete sources before copying
four variants of each into `Understory.blend`. All copied positions, UVs and corner
normals match their originals. The shrubs retain three source LODs (931–10,835
triangles); ferns retain their single 784–2,384 triangle source meshes.

The source shrubs are 19.5–28.1 cm tall; native scales 1.5–2.5 make low plants rather
than large bushes. Ferns are 21.3–42.8 cm tall and use scales 0.85–1.3. Two CPU Blender
views show distinct, intact silhouettes. Source cycle 1/3; native visual cycle 1/3.

The first export retains quads, which the triangle-only verifier correctly refuses.
A separate export uses Blender's explicit loop triangles and their UV/corner-normal
mapping, without resaving the source. Sixteen FBX files pass unit, topology count,
material-role, UV-count, normal-length and bounds checks; maximum bounds error is
0.000001669 cm. Original quad exports are retained as preparation evidence.

Blender bakes the shrub's actual HSV-adjusted base and mask-weighted transmission
colour through its shader nodes into 8-bit sRGB textures. The fern uses its original
8-bit diffuse. Native lighting uses Two Sided Foliage, so identical Blender/Unreal
lighting is not claimed. Publisher DirectX normal maps are linear and not flipped
again. The source files remain unchanged and the derivative is reopened clean.

## Native preparation and placement

Unreal MCP inspects the clean production level and preserves all 1,271 existing
package hashes while adding nineteen assets: eight meshes, nine textures and two
materials. Both materials compile without errors and every asset is explicitly saved.
Public render buffers verify all sixteen mesh levels against their exported triangles:
positions agree within numerical rounding, UV error is at most 0.000000030, and normal
component error is at most 0.0039371. Tangents and stereo appearance are not verified.

The first ground planner mistakenly restricts a PhysicsActor trace to COLQ traversal
surfaces. Those surfaces intentionally ignore PhysicsBody. A recorded native control
compares that empty result with the full navigation cohort; the COLV safety terrain
answers the same profile. The corrected planner resolves all 80 roots without moving
the patches or relaxing slope/height/spacing thresholds. It excludes the fifteen saved
shore rocks, tree roots and the shore boarding corridor. The initial missing rejection
detail is corrected in a second read-only planning receipt; neither run places plants.

An initial spawn encounters the Python Transform constructor's Rotator requirement
after creating one empty actor. Read-only inspection proves that exact empty actor
and all existing world observations. The corrected operation converts all poses before
population and reuses the inspected actor. It then verifies all 80 poses, eight public
component bounds, render-only collision and automatic LOD policies. This preparation
error occurs before the first native visual review; it is not a second art cycle.

Six matched native views are inspected: shore close/mid, grove close, pier, aerial and
the opposite grove approach. Two initial farther grove views are obstructed by existing
coarse canopy and excluded from distance/fade acceptance. No density increase or
material retune follows the first candidate. Close shrubs and ferns add useful detail;
the aerial and pier composition changes little. The existing broad forest, repetitive
limestone, flat shore transitions, simplified aircraft and uniform water remain open.

## Performance and persistence

Two held cameras use six 240-frame candidate/hidden controls each, with four seconds
of warmup and 230 retained frames. Each finite callback restores all plant visibility,
camera, Game View, console variables and dirty state. Results are RTX3070/D3D11/SM5,
monoscopic editor, screen percentage 100; they do not pass headset/native 90 Hz.

| View | Added GPU median, three pairs | Whole candidate GPU median |
|---|---|---|
| Shore close | +0.0082 / +0.2264 / −0.1117 ms | 8.326–8.610 ms |
| Grove close | +0.0154 / +0.1439 / +0.2043 ms | 18.803–18.863 ms |

Shore timing varies with the existing shadow pass; the small negative pair is not an
optimization claim. Base-pass differences are +0.042–0.045 ms at the shore and
+0.035–0.215 ms at the grove. Draw-call medians add 40 and 16 respectively. The grove's
total cost still exceeds a native 90 Hz budget; broad planting remains pending.

Fresh editor 41964 verifies the saved 344-actor world, all 80 plant poses, eight bounds,
texture/mesh settings, previous forest policies and 1,290 package hashes with no dirty
assets. Three fresh images confirm shore/grove/aerial appearance. All 1,270 pre-existing
non-map packages and six unrelated working-tree edits remain unchanged.

Map SHA256: `493c1bd078e49e2cb244efc5d85371bdac55561f3193d1d8c5b36b38135764dc`.
Both owned editors exit normally; the final log closes at 09/08/26 14:26:20 Sydney.
Blender 39516 is explicitly stopped after saved/clean source inspection. No engine is left
open. The archive contains 233 hash-verified payloads totaling 142,841,918 bytes.

Next: improve the rock-to-sand ground transitions around the three shrub patches with a bounded native material/contact study. Inspect current surface bindings and root/contact views first; preserve existing plants, terrain, collision and walking/boarding routes. Then review moving plant readability and fade before wider planting. Keep understory source/native cycles at 1/3, floor cycles at 2/3 and all prior canopy/cliff caps; do not repeat passing import, timing or fresh checks unchanged.

![Grove before planting](before-grove.png)
![Saved ferns in the grove](saved-grove.png)
![Saved shrubs around shore rocks](saved-shore.png)
