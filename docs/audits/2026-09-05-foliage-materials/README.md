# P1.F — correct leaf and bark assignments

The generated world assigned bark to foliage faces and leaf material to trunks by slot index.
The fixed [resolver](../../../scripts/game/foliage_material_slots.py) uses imported material
names and the [pinned FBX polygon-material audit](../../../scripts/game/foliage_source_slots.json).
Unreal prunes unused source slots: driftwood is bark-only, ferns/moss are leaf-only, and
trees use two to four source slots. Rim prototypes are broadleaf. Three source leaf tones
currently resolve to the existing MI_Leaves_Mid; per-tone shader work is still separate.

The reviewed [MCP entry point](../../../scripts/game/repair_foliage_materials.py) inspected all
41 generated HISM batches / 20,271 instances, changed material overrides on 24 components,
saved the map and passed verification in a different editor PID (5944 -> 35044). Mesh and
material asset bytes, instance transforms/counts/custom data, collision, flags and other
recorded static-mesh component fields were preserved. Twelve focused host controls pass.
The future world builder now uses the same named-slot resolver.

Two initial read-only preflights failed before mutation: a private collision-response field
was not reflected, then unused FBX slots were incorrectly expected after import. Those
failures and the passing corrected preflight are retained. The apply result is map
8296d9ff…f60dfd. Canonical shared-light verification then saved/reopened map
7ad26db2…ad343f; a final MCP snapshot and whole recorded-field comparison confirm the same
foliage assignments and preserved component data. Zero gen:perf actors remain.

All three fresh captures were inspected. Green crowns and visible brown trunks replace the
inverted brown canopy in the cove and exterior views. Retain this correction. The foliage
geometry is still coarse, the canopy repetitive and the water/sky inadequate; geometry LODs,
grounding, cost and stereo quality remain unaccepted. No vegetation L1 or G-VISUAL pass.

The capture manifest passes; the complete returned legacy diagnostic has 37 PASS / 17 FAIL
among 54/55 identities, still missing ue02 saturation-in-water. Colour masks can also confuse
green plants with water, so these raw numbers do not replace visual review. The
[archive manifest](archive-manifest.json) binds 29 byte-verified payloads including the raw
MCP receipts, snapshots, three images, capture logs and whole returned grade output.
