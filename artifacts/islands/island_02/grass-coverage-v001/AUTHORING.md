# GrassCoverage01 — native beach surface revision

The unchanged Blender geometry/placement authority is
`../beach-grass-v001/DriftwoodCove_BeachGrass01.blend`, SHA
`a492731461a0c40343563a5bdf8b3dbd8ee412a4f188572b3115b0678846e80d`.
Do not reconstruct the approved canopy from this composite source. Its separate tree
authority remains SHA70cb1024bca40021aa288dd995951d727f253d9a8c15a03eb317b27814dc0181.
All five original ShoreGrass meshes, UVs, blade geometry, LODs and283 beach poses remain.
No duplicate full blend is needed for this Unreal-only material and grouping revision.

## Reproducible native recipe

Use serial Unreal MCP through `new_island_rock_patch_native.py` prefix
`ART_ROCK_PATCH_GRASS_COVERAGE1_`. `native-pilot.py` owns guarded operations.
INSPECT requires the exact previous saved world. PREPARE duplicates original material,
adding `saturate(BaseRGB / max(rawAlpha.R, .05))` before its existing .75 colour gain.
Normal/roughness/subsurface model and .28 clip remain. Duplicate original alpha with
red-channel coverage threshold .64, preserving alpha coverage while generating mips.
The raw original alpha is retained for colour correction; the copy drives masking.
PREPARE_BOOST adds1.65 mask gain after alpha*instanceFade; SELECT_SOFT retains that graph.
Coverage without the gain has little effect in the inspected close view.

SPLIT_BEACH uses the saved source-name/index mapping to partition283 beach transforms
from the original five groups. Five new NoCollision HISM groups use the same meshes,
LOD distance scale, culls and shadow policy. The original4,606 canopy transform multiset
is exact despite remove-instance ordering changes. All other observed world fields exact.
`split-proof.json`, `world-split.json.gz` and `scope-proof.json` bind this representation.
Later tools must use these new groups and source-name mapping, not old beach indices.

Saturate's actual default pin is empty-string. Initial preparation failed at `Input`,
before scene assignment. INSPECT_PARTIAL inspected12nodes; RECOVER_PREPARE connected the
existing graph and saved it. No original asset was edited and no failure was hidden.

## Verification and continuation

`visual-review.json` distinguishes actual inspected stills/motion samples from captures.
Finite motion restored camera/settings/world exactly. Four600-frame ABAB captures compare
the original and candidate material on the same five partitioned groups. This measures
material cost only, not partition overhead or headset performance. Source tips still show
fine aliasing; whole-environment and played/stereo acceptance remain open.

Offline reflection07 captures1024pixels per face, hides physical water, and removes its
capture actor after baking. Copied water graph changes only the cube; all MI parameters,
physical water, accepted cliffs/contact mask, camp, jetty and controls remain exact.
SAVE retains the previous map as `JourneyBeforeGrassCoverage.umap.rollback`; LOAD_SAVED
requires a fresh editor and verifies exact world, package hashes and original graph.
The earlier two comparison materials are retained unassigned for reproducibility.

The first fresh check rejected five newly spawned `BillboardComponent_6` names becoming
`BillboardComponent_1`. Read-only inspection and `actor_primitive_scope` proved that each
is the same inert editor-only decoration: hidden in game, no collision/overlap/shadow or
physics. The comparison normalizes only those five names and retains every property.
The complete HISM payloads and all original actors compare unchanged. Unreal colour
wrapper memory addresses already use the existing semantic colour comparator. No scene
repair was needed. Both pre-save and fresh raw observations are retained.

Continue from GAME-STATE, preserving this revision. Broader canopy/water/light integration
is higher priority than another isolated tiny grass adjustment. No claim of AAA approval.
