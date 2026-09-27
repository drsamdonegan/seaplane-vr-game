# H198 — home forest composition

User direction NI-D15: both islands should become beautiful, natural environments
following the references. No further flight testing. H197 already adapted the smaller
island's water, detailed foliage, shoreline dressing, coastal boulders and gentler
reflected cliff light to the home island. This pass refines the home forest's composition.

## Saved art

- 3,770 existing broadleaf trees in 18 groups now have coherent variations in height
  and crown width. Their original root positions and yaw remain unchanged.
- 35 trees were removed to open six irregular clearings. These contain 16 low limestone
  outcrops and 78 shrubs, using the smaller island's existing detailed assets.
- Ground contacts were measured from native terrain. The new rocks use the existing
  rock collision; shrubs and canopy keep their existing no-collision behavior.
- The home lagoon reflection was recaptured from the final scenery. The water shader
  and material instance were copied solely to bind that new reflection cube.
- The map saved and reopened with 674 actors. The exact world comparison permits only
  the 18 canopy instance lists and their derived hash/count, 19 new scenery actors,
  and one water-material binding. Smaller-island actors and gameplay systems match
  the starting world. No C++, Blueprints or aircraft inputs changed.

`canopy_plan.py`, `canopy-plan.json`, `glade-plan.json`, `native.py`, `views.json`,
`saved-manifest.json` and both compressed world snapshots describe the saved result.
`native.py` is guarded CLOSED; inspect and bind an editor explicitly before reuse.
`final-*` images show the native art review. Six `delivered-*` images show the
actual packaged result, all visually reviewed. Build/cook/archive checks passed and
both launchers select `D:/SeaplaneVR-Builds/home-canopy-beauty-1/archive/Windows`.
Consult `delivery.json` for the exact package and selector hashes.

## Rejected work retained

The eastern outer-cliff prototype adds finer relief but still has artificial broad
folds and crease defects. It was reverted before the production map was saved.
Its 1,114,918-triangle trial asset was removed from Unreal. Original nine render sectors
and colliders remain. LODs, matching collision and final visual approval were never
claimed. FBX units were caught at the native bounds check: Interchange imported raw
metres, so the review used actor scale 100. That preview convention was never shipped.

Several earlier source attempts failed topology/area checks. Their receipts remain.
Large rejected `.blend`, `.fbx` and `.npz` intermediates remain on the local D-backed
authoring volume, listed with hashes in `local-source-manifest.json`; they are not
new runtime dependencies or uploaded production assets. The pinned original source
and author/refine/export scripts are the reproduction inputs.

A tree-root blend experiment was also reverted. An explicit red-material identity
view showed that the pale patches under the trees belonged to separate terrain,
not the root material. All five new experimental materials were removed. Temporary
root lowering was undone; original elevations and materials are retained.

The first save comparison caught the changed transform hash as an unlisted derived
field. Actual transforms had already matched the placement plan; the expected scope
was corrected to include their hash, then save/reopen passed. The first close request
correctly refused the unsaved rejected mesh; it was removed before normal editor exit0.

## Visual verdict and next work

The forest has less uniform height and more readable clearings while keeping a lush
canopy. The waterline and accepted small island remain coherent with H197. This is
an incremental environment improvement, not final AAA acceptance. The large island's
outer cliffs still have oversized rounded tiers; future work needs a structural
limestone replacement, not another radial smoothing pass. A useful next source approach is to rebuild a vertical wall
strip between the retained shoreline and rim boundaries, using the smaller island's
layered limestone as the shape reference, with matching collision and appropriate
LODs. Do not resume displacement of the existing folded faces. Prioritize reference-led
coast, lagoon and beach views. Flight/route tuning is not a prerequisite.

The distant home island loses its canopy silhouette when viewed from the smaller
island. A future distance-representation pass should address this visible art gap.
