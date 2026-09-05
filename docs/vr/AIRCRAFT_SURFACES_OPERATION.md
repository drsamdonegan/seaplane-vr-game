# Fixed production surface operation

Source entry point: `scripts/game/author_production_aircraft_surfaces.py:main`.
It wraps the unchanged `aircraft_surface_materials.py` helper from R e7942f8.
No engine run is claimed by this source preparation.

Register only the fixed modes below, safe run ID and exact predecessor receipt hash.
There are no caller paths, colors, components, arbitrary script or map inputs.

| Mode | Environment / prerequisite | Successful result |
|---|---|---|
| AUTHOR | `SEAPLANE_AIRCRAFT_SURFACES_MODE=AUTHOR`, `SEAPLANE_AIRCRAFT_SURFACES_RUN_ID`; exact recovered production map and empty destination | `MATERIALS_SAVED_SHADER_VERIFIED` |
| APPLY | mode/run ID plus `SEAPLANE_AIRCRAFT_SURFACES_PREVIOUS_RUN_ID` and `SEAPLANE_AIRCRAFT_SURFACES_PREVIOUS_SHA256`, naming successful AUTHOR | `SAVED_TEN_OVERRIDES_VERIFIED` |
| AUDIT | same keys naming successful APPLY; different editor PID and exact saved map/material bytes | `FRESH_TEN_OVERRIDES_VERIFIED` |

Each receipt is new `gates/mcp/<run_id>/builder.json`, schema
`production-aircraft-surfaces-v1`, with `ok`, `result`, `mode`, `pid`, `run_id`,
`authored_sha256`, `map_sha256`, exact two `material_files`, ten `component_paths`,
`protected_unchanged`, `source_inputs_unchanged` and `acceptance_eligible=false`.
AUTHOR creates/saves only two materials. APPLY changes ten slot0 overrides, saves only
the map and reloads. AUDIT reads/reloads only; it also verifies the two saved material
graphs after a fresh process. No failed or partial predecessor can advance the sequence.

The fixed input is the native cockpit recovery `cockpit-instance-recovery-1`, SHA
`9a83cfb8f09ddeb6c04d07bf020b3fffd2ab664018d1d87a052f3fbd1fcbe0bd`, with map
`eb46bbab852fc292587628ba05d1e815b0790acbb77cdfdca7876da8d6cda263`. The original
failed assignment stays failed. All historical protected Content packages must retain
their bytes. Their geometry/scene/default/pose evidence remains bound to the exact
receipt; historical execution fingerprints are stored separately under
`historical_execution_sha256`. The operation captures **current** source, config and
DLL fingerprints in `current_execution_sha256` and requires them unchanged during the
operation. It does not demand equality with old C++ receipts after build10, or overwrite
their hashes with current ones.

Every mode rechecks the current native 266+7 actor/107 navigation scene, all28 visual
mesh references, parents/transforms/render/collision state, seven anchors, mooring,
gangway, flat provider, saved aircraft defaults and presenter/control settings.
Only material/override arrays on the exact ten selected component paths are exempted
from world snapshot equality. The five CockpitClose meshes and their materials remain
protected. Original materials, meshes, Blueprints, maps and other Content are hashed
before/after; only the two owned packages and APPLY's one map may change.

APPLY copies the exact prior map to `before-surfaces.umap` beside the receipt. Native
setters run in the helper's short-lived scope; dirty checks return strings only.
Actor/UObject locals are cleared before reload. No package list or world object is
retained across `LoadLevel`; existing object identities are re-enumerated after it.
If save/reload fails, retain the result and inspect the candidate; no auto-deletion,
recreation or invented predecessor pass.

Matching quarter-view and nominal-seat pixels still need inspection with unchanged
exposure after shaders complete. A graph/persistence result is not red-paint visual
acceptance or proof of clear stereo glass. The windscreen remains its existing closed
slab, and PSVR2/client/transparency ordering/comfort remain separate checks.

Root's subsequent read-only native legacy inspection found connected BaseColor and
Opacity inputs in the shared Phong parent, and no matching shader compile/fallback
errors in the inspected logs (`gates/legacy-phong-*.json`). A legacy graph fault has
not been established. These two owned shaders remain a controlled material comparison;
their use must not be described as proof that an imported graph was broken.
