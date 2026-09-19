# ReefShelf01 — submerged limestone detail

NI-AAA working pass26, 2026-09-19. Parent checkpoint4cedcc40.
The user accepts the cliffs and asks for beautiful trees, beach and water. Original
reference1 shows irregular limestone visible beneath clear shallow water. This pass
adds that missing middle-scale detail without altering the accepted landform.

## Source and placement

`source.py` ran through official Blender MCP in sole owner24476. It first inspected
BeachGrass01 (SHA a4927314...) and cast1,597 survey rays on the current seabed.
`recipe.json` seeds a deterministic, irregular density field; four existing CovePebble
meshes are instanced at32–130cm nominal widths. Flattened, tilted stones intersect the
measured terrain rather than floating above it. Every vertex was checked for contact
and submergence.124 placements survived surface, cluster-gap, spacing and route exclusions.

`DriftwoodCove_ReefShelf01.blend` was saved and reopened. Its SHA is
f3b42177d2a6aa40c965cae978ef3e64729201fc6a3b54f589255308747ff065.
7,910 existing object transforms, mesh geometry/normals/UVs/material assignments and
parents match the protected source observation. Scene now has8,034 objects. The separate
CrownLOD tree source remains authoritative for native tree assets; do not reimport old
master-tree proxies. New geometry is limited to linked instances of the four existing
168-triangle meshes; no external assets or licenses were introduced.

The38m central strip and radius-expanded34×31m turning ellipse at(0,181)m exclude stones.
All stones are outside these envelopes, with highest vertex at-0.68768m and maximum
protrusion0.27745m above the sampled seabed. They are visual NoCollision dressing, entirely
submerged on peripheral shelves. Existing terrain collision, physical water, arch and
berth remain unchanged. These measurements are not a played taxi demonstration.

## Native art and review

`native-pilot.py` is dispatched through serial Unreal MCP as
`ART_ROCK_PATCH_REEF_SHELF1_*`. Current world was inspected before four new HISM groups
were added. All589 previous actors match the complete existing observer record; there
are593 actors now. Source positions match exactly in native coordinates; quaternion and
scale roundtrip error is below6e-15. Culling160–210m, no shadows, overlap or collision.

The first comparison reused M_BeachPebble03; its bright warm stones looked pasted on.
That treatment is rejected. `material-config.json` and `material.py` create the dedicated
M_ReefStone01 with cooler, darker per-instance limestone values and existing scanned
grain/normal textures at24cm. Native shader compile reported no errors. Only the four
new groups use it. Original meshes and materials are unchanged.

Actual matched close views, a broad shore view, bowl waterline and3 sampled frames from
a42-frame moving review were inspected. `visual-review.json` lists precisely what was
viewed. Stones now read through the shallows, though the shelf is still sparse and rounded
compared with the references. This is retained progress, not final AAA acceptance.

Existing water graph, parameters, light functions and offline reflection08 are unchanged.
No new above-water subjects were added, so a new sky/cliff reflection bake was unnecessary.
The existing reflection band's cause remains unresolved; do not present this as its fix.

## Persistence and delivery

Native save21952 and fresh editor24236 verify the map, all placements, material binding
and saved asset hash. Only names of new inert editor-only billboards are canonicalized
across restart; their complete properties and every runtime field still compare exactly.
No C++ or Blueprint changes. Both source/editor owners close cleanly.

The audit linked below owns packaged evidence, timing limitations and active next work.
Reproduction: inspect current parent, source inspect/author/save-reopen, close Blender,
native INSPECT, matched views, APPLY, MATERIAL, moving review, SAVE, fresh LOAD_SAVED.
Prior source and `JourneyBeforeReefShelf.umap.rollback` remain as rollback. Do not replay
mutations into an already changed world or overwrite an existing version.

[Review and delivery](../../../../docs/audits/new-island/2026-09-19-reef-shelf/README.md).
