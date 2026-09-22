# AAA127: source continuity studies rejected before import

NI-AAA remains active. This is source diagnosis and review progress, not a delivered
beach change. Parent checkpoint: 59a8fb8f394d87e1398da667480499320963d535.
The current camp-detail-1 build, island, jetty and moving cliff caustics are unchanged.

## Findings and evidence

Accepted ShorelineForm01 was opened through official Blender MCP, with its hash and
all 1,492,609 vertices verified. The surveyed patch contains one visible upward
sediment surface (8,493 triangles) and a buried underside (645 triangles). The second
ray hit is not evidence of visible folding. See surface-components.json and survey.

The horizontal deformation study preserved height and broadened the shallow shelf.
Its initial guide folded 54 triangles and was refused. A constrained solve removed
folds (proposal1194a485), but the neutral oblique render revealed a steeper deep bank.
REJECTED. Its arrays and assessments use the plan-warp01 suffix; the unsuffixed
before/after-neutral images and neutral-preview.json also belong to that study.

The next study inspected the actual clearance evidence instead of inheriting the old
Y213 art freeze. The measured inflated turning sweep reaches Y197.753m; formal6m
route controls reach Y185. This permits investigating a broader grade while keeping
whole faces throughY199 unchanged. It does not establish a new gameplay acceptance
threshold: the provisional2m near-jetty channel requires fresh actual berth/wave and
native collision evidence before any promotion. See clearance-design-basis.json.

Current proposal a33404af raises2,514 vertices across5,371 faces, at most4.6823m,
with unchanged XY/topology/dry vertices/shore-root faces. All286 checked fixed props
retain identical support heights.18 cross/alongshore profiles and two actual Blender
neutral AFTER renders show a gentler bank, but oblique ridges remain. The matching
BEFORE renders use the same camera, neutral material and lighting from the first study.
These isolated source renders omit water, rocks and props; they are not Unreal review.

Exact affine clipping of880 surface triangles to the proposed channel rectangle
found114 newly shallow triangles despite the earlier vertex ceiling passing. The
worst originally-deep triangle reachesZ=-1.10276m inside the intended2m channel.
There are also81 preexisting shallower triangles; this rectangle is not a verified
berth envelope. REJECT current proposal before authoring/export/import. Do not use
the vertex-only claim in proposal-review.json as navigation acceptance.

The affected tessellation has plan edges up to10.179m and a maximum aspect measure
of401.779. This is evidence that interpolation and shape control need attention,
not proof that tessellation alone explains every visible ridge. surface-diagnosis.json
records exact offending and extreme triangles; check-surface.py reproduces the check.

## Current state and next action

Blender18228 reopened the original clean after every preview and closed through MCP.
ownership.json verifies no Blender, Unreal or game owners and no8000/9876 listeners.
No source mesh was saved or exported; no Unreal editor/import/native mutation occurred.
Production remains the625-actor AAA122 world, mapSHAf5742161, current camp-detail-1
launchers. Full NI-AAA visual, played and headset acceptance remains open.

Next: implement a locally refined or remeshed continuous sediment patch with shared
boundary topology, interpolated source UV/colours/materials and explicit whole-triangle
clearance constraints. Derive the near-jetty corridor from the actual aircraft berth
and jetty, including wave margin, rather than treating the provisional rectangle as
already sufficient. Retain the measured turn region and current root support. Inspect
neutral oblique/close shape and both profile directions before source export. Do not
repeat a height lift on the existing long triangles, freeze fragments to mask defects,
or import either rejected proposal. Only then integrate stone contacts, CURRENT
CoastColumn03 bathymetry, native collision and matched Unreal visual/motion review.

## Traceability

The initial namespace beach-surface-v001 collided with AAA98. Before scene mutation,
its overwritten baseline/helper were restored byte-for-byte from HEAD and their
checkpoint hashes verified; two newly added task files were moved to this unique
beach-continuity-v001 folder. setup-recovery.json records the recovery. Older source
folders must remain immutable. A plot invocation used a Python environment without
matplotlib; rerunning with installed Python312 succeeded. No acceptance depends on
that failed invocation. Preservation and checkpoint receipts cover the final files.
