# Repaired pines saved on the lagoon rim

64 existing rim trees now use the repaired pine, with finer branch silhouettes and a greener
foliage material. This is a saved partial environment improvement after two visual cycles.
Most of the island still uses the earlier coarse canopy, and the AAA visual gate remains open.

Unreal MCP performed all scene and material changes. Existing Blender-authored pine assets
were reused. No physics, XR, controls, aircraft, terrain geometry or runtime C++ changed.

## Visible change

Before, at a fixed aerial inspection camera facing the rim:

![Original rim trees](rim-before.png)

Saved result at the same camera:

![Saved repaired rim pines](rim-after.png)

The new branches and thinner trunks improve close detail. The crowns remain relatively sparse,
the trees still share one source form, and the existing placement follows the terraced terrain.
These shortcomings need further work; preserving a position does not make that position good
art direction. The surrounding coarse canopy makes the limited replacement boundary visible.

The first cycle looked pale and yellow from above:

![First-cycle foliage colour](overhead-cycle1.png)

The second cycle multiplies leaf base colour and transmission by a shared linear tint
`[0.55, 0.78, 0.48]`, producing a greener result:

![Saved overhead foliage colour](overhead-after.png)

[Original overhead view](overhead-before.png) is retained for comparison. The tint changes
neither opacity wiring/threshold/mip selection nor geometry, normals, tree poses or height.
The material compiles with no reported errors and was explicitly saved.

All images are unedited native Unreal captures, 2038x788, FOV90, Game View, with a held-camera
warm-up. Seven before/after camera records match: beach, pier, whole-island aerial, forest
oblique, rim close, rim wide and rim overhead. Two additional ground-surveyed interior views
were obscured by existing trunks/canopies; they remain diagnostic baseline evidence and were
not used for the principal matched comparison. Rim camera terrain sightlines pass natively.
These aerial inspection cameras do not prove a walkable player path or a flown journey.

## Saved scope and verification

| Item | Evidence |
|---|---|
| Selection | 64 existing trees nearest the beach review point; exact original actors, components, indices, poses and meshes in [native plan](native-plan.json) |
| Height policy | Original roots and quaternions retained; each pine receives a uniform scale matching its previous tree's all-LOD height, approximately6.28–12.54m |
| Population | 64 instances removed from15 existing HISM groups; one new64-instance HISM. Total forest count stays18,367:18,303 original trees plus64 replacements |
| Pose readback | Position error0cm; quaternion component error at most2.30e-8; scale error at most2.35e-7, within the existing float-instance tolerance |
| Remaining scene | Native comparison verifies all remaining original poses in the engine's removal/swap order and all other observed fields;334actors total |
| Rendering policy | Four existing custom LODs36,184 /24,234 /7,762 /2,082triangles; automatic LOD selection,0–220,000cm cull interval, shadows, no collision/overlap/physics |
| Route scope | All64 transformed all-LOD bounds avoid the existing dock/departure prisms. This is conservative visual clearance, not a new flight or collision-query acceptance |
| Persistence | Fresh editor43540 reproduces the saved334-actor world,64poses, material/tint/texture facts, LOD settings and public bounds; zero dirty packages |
| Native package bytes |1,215 total: the map changed and one material was added;1,213 prior packages remain byte-identical. All1,215 saved bytes persist after the fresh session |

The one new package is
`/Game/SeaplaneVR/Environment/PineForestTrial_V1/M_PineForest_Leaves`.
The new actor is `Corrected_Pine_Forest_Trial_01`, using the saved repaired mesh and three
existing bark/trunk materials plus the new foliage material. The previous source pine,
opacity assets and all mesh bytes are unchanged. Public instance/component bounds were
checked; private HISM cluster readiness was not observed.

[Preservation receipt](preservation.json) records map/material hashes and the six unrelated
tracked files that remain untouched. [Camera bindings](camera-bindings.json) link the exact
native images to matching camera metadata.

## Verification correction

The first fresh audit stopped because Unreal regenerated an inert editor billboard name
(`BillboardComponent_5` became `_1`). A complete host comparison found this was the only
difference in candidate facts. The verifier now checks every nonidentity billboard field,
requires an editor-only BillboardComponent, then normalizes only its path for comparison.
The same fresh session passes without asset edits or another restart. Runtime comparisons
and numeric tolerances are unchanged. The failed receipt and pre-fix helper are archived.

Native editor43308 and fresh editor43540 both exited normally. Camera capture restores its
original camera; saving restored Game View and selection. No headset game was running when
this work began, and the user's prior GPU-release authorization remains recorded in GAME-STATE.

## Current limits and next work

The trial used2/3 visual cycles. EF3, EF4 and EF10 remain parked3/3; their caps were not reset.
Source correction and the preceding isolated native review were completed prerequisites.
The trial profile is now `SAVED_PARTIAL`, preventing another initial placement.

Next, inspect moving LOD behaviour and rendering cost on these64 saved trees before broad
forest replacement. The lowest pine LOD loses substantial crown coverage; a forest-wide
replacement also needs convincing variation and a sustainable VR cost. Any further trial
refinement stays within its remaining cycle. Current `review_corrected_pine_forest AUDIT`
is the scoped334-actor audit; old unassigned-asset/333-actor audits are historical evidence.
Do not repeat successful source import, geometry readbacks or unchanged persistence checks.

The overall environment still needs natural cliff joins and strata, better water/shore
contact, ground dressing, pier detail and a finished aircraft. A current combined package,
actual PSVR2/Sense journey, moving stereo appearance and native90Hz performance remain open.

Current whole-scene views, showing those remaining gaps:

![Current saved pier view](pier.png)

![Current saved island aerial](aerial.png)

`evidence.zip` contains134 indexed payloads: native operations and world observations,
matched/excluded captures, process records, profiles and executed helper versions.
