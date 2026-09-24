# WaterBake01 — local static environment reflections

AAA-18, 2026-09-19, parent `39d21ab1f8d43ebd2b971c0b29ee2202e5b088af`.
User NI-D09 accepts the cliffs and requests beautiful trees, beach and water.
This pass retains a water-only material improvement. NI-AAA remains ACTIVE.

## Authored change

Serial official Unreal MCP, through `ART_ROCK_PATCH_WATER_BAKE1_*` and
`native-pilot.py`. No C++/Blueprint, Blender geometry or gameplay changes.
`prepare-material.py` is the exact graph-authoring source; `capture-recipe.json`
records the offline SceneCaptureCube at world [243669.6,324892.8,100]cm.
Six 1024-square linear HDR faces are captured once with current lighting and the
sea component hidden. No shared reflection rebuild or global clip-plane override.
The temporary capture actor is destroyed before any production save.

New assets in `/Game/SeaplaneVR/Islands/Island02/WaterBake_V1Trial/`:

- `T_LagoonReflection01`: static BC6H cube with mips, sampled by the material.
- `M_WaterBake01` and `MI_WaterBake01`: copies of BeachProfile02 water.
- `RT_LagoonBake01`: unassigned authoring target; no scene capture remains at runtime.

Five new graph nodes transform the existing wave normal, restrict the reflection
to the destination lagoon, fade its old specular contribution and add the sampled
environment with ellipsoid parallax and the engine's approximate environment BRDF.
The lookup fades at the lagoon perimeter, foam and shallow contact. Outside its
mask the old specular and emissive formulas are retained, including at the home island.
All 110 old nodes' enumerated graph fields, inherited instance values and six other
outputs are exact. `scope-proof.json` records the reader's property-coverage limit.

## Preservation and delivery

`saved-manifest.json` owns current map/package/source hashes and fresh-editor proof.
Save PID23960; fresh PID21716 verifies 584 actors, 1,162 plants, their original poses,
root custom data/LOD/velocity settings, lights, beach parameters, water graph and
clip0. Only GEN_Sea's material binding changes. BuiltData stays148e438f... and
accepted ShoreFinish01/CrownLOD01 sources stay90f27c6c.../70cb1024....
The old map is retained as `JourneyBeforeWaterBake.umap.rollback`.

`prepare-delivery.py` creates the scoped package helpers. Build controls are in
`gates/mcp/aaa18-water-bake-package-1/`; archive is
`D:/SeaplaneVR-Builds/new-island-water-bake-1/archive/Windows`.
Do not select it without `package-reverified.json`, cook dependency proof and
successful current packaged camera/startup receipts. `select-build.py` changes
only `packaged_build` in the two existing launcher configurations and preserves
the prior `new-island-crown-lod-1` archive.

## Evidence and limits

Read `docs/audits/new-island/2026-09-19-water-bake/README.md` for actual captures,
timings, current package checks and known defects. Native ABAB uses600 frames per
phase; GPU medians12.98280/12.90185/12.90690/12.94010ms, paired changes-.08095/+.03320ms,
885 median draws throughout. No meaningful added GPU cost measured in that editor view.
All profiling/camera callbacks completed and restored their settings.

The motion exports preserve all45 baseline and41 candidate frames at their actual
sample intervals. Only the named samples were visually inspected, about3fps evidence;
this does not establish full-rate flicker, player control, headset or90Hz acceptance.
Static baked reflections cannot update with moving actors or changed lighting.
Ellipsoid parallax is approximate. The distant smooth arch strip remains partly
visible. Re-bake after significant future cliff/tree/light changes; do not run a
per-frame capture or revive AAA-17's rejected expensive planar method.

Next art action is WP-03 foliage card lighting/noise, then natural beach/jetty close
detail. Preserve the accepted cliffs, near-leaf geometry, .6665 coverage, CrownLOD01,
all1,162 placements/root data and the retained depth/refraction/shore treatment.
