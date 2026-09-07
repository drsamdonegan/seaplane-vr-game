# EF12 — shoreline grass saved and fresh-verified

Five Blender-authored grass variants now populate eight shoreline patches in Unreal:
**581 clumps in five HISM groups**, saved after one native visual cycle (**1/3**). Close views
show thin, varied dry grass around the scanned rocks. The broader beach/pier composition
changes little at distance; this is a small detail improvement, not AAA acceptance.
Fresh-editor persistence passes. Distance readability, moving LOD/fade and stereo cost remain
open; private cluster readback is unavailable through the current public inspection API.

![Native grass close view](native-1/grass-close.png)

## Fresh verification and distance review — 20:25 Sydney

Hidden NoHMD editor45196 passed `groundcover_assets AUDIT_ASSETS` and `groundcover_scene
AUDIT`: all333 saved actor observations,581 instance poses, five groups, material/LOD facts
and public component bounds persist with zero dirty packages. After normal editor close,
all1201 Content package hashes and six unrelated tracked file hashes remain unchanged.
Camera/Game View were restored. No scene, material or geometry changes were made; the
visual change/review count remains **1/3**.

Eight static Game View images were inspected. The first four distance views cross a rock
ledge and are excluded from fade acceptance. A clearer northwest approach shows fine grass
at5m, but it is not readily discernible at20m, before the configured35–45m fade range. It is
absent in the40m/48m target views. These stills do not establish automatic LOD selection,
smooth moving fade or the cause of the early loss. Thin blade coverage, texture mips and LOD
contribution need a controlled check before changing density or claiming a shader defect.

![Clear approach at five metres](fresh-1/near-5m.png)
![Clear approach at twenty metres](fresh-1/mid-20m.png)

`fresh-1/evidence.zip` retains46 verified raw/source/capture/process files; its index includes
exact hashes. Both approaches and camera settings are retained. The capture helper now accepts
an optional manifest of one to eight uniquely named views; its existing default views remain
unchanged. A separate cockpit handoff inspection refused the newer Content baseline before
mutation; that failure and the current actor/component snapshot are retained without weakening
the historical guard. Native ownership returned to the controls task at20:25:21Sydney.

## Native checkpoint — 2026-09-07, 19:57 Sydney

Hidden NoHMD editor31492 first passed the fresh EF11 shoreline audit, preserving all1191
native package bytes. Grass asset INSPECT/IMPORT and scene INSPECT passed. Ten saved packages
contain five four-LOD meshes, four textures and one masked Two Sided Foliage material. Native
readback verifies source dimensions, LOD triangle/UV/material roles, full-precision UVs,
preserved normals/tangents, disabled section collision, culls and the complete nine-node
material recipe. Source Value0.49999991, translucency0.30000001, IOR-derived specular0.23701350,
alpha clip0.42 and per-instance distance fade are present in the saved shader.

The deterministic placement resolved actual query ground and conservative rock exclusions
before spawning. Seven patches reached their requested counts; one reached76/85 because
of spacing/exclusions, giving581/590 total. No accepted root missed the ground; source
scales0.85–1.3 and0.4cm root burial were applied. All generated poses read back with zero
position error and quaternion/scale error below1.4e-15. All328 previous actor observations
remain fixed, including the rocks and route geometry. Grass components use NoCollision,
no overlaps and no simulation. Public component bounds enclose every transformed mesh bound.

The initial PREVIEW stopped only at the reused native tree inspector: that C++ function is
deliberately restricted to21 frozen forest prototypes. Subsequent read-only diagnosis found
that `NumBuiltInstances` is protected from Python (snake-case lookup also failed). No second
placement or visual mutation was made. CURRENT3 then passed the appropriately scoped public
instance/material/bounds readback. **Private cluster readiness and built-render counts are
not verified**, and no C++ bypass or broader tree-audit pass is claimed. Initial source is
committed in G6263fae1; final source and all failure receipts are retained. Intermediate
read-only property-probe source revisions were not individually snapshotted.

Five held-camera Game View images were inspected. The close shot shows separate narrow
blades without the pine pilot's broad bright atlas cards. Grass remains sparse and subtle;
this does not establish moving stereo quality, distance transitions or reference-level
environment quality. SAVE passed with zero dirty packages. Camera/Game View were restored,
editor31492 closed normally and exit was verified at19:57:09Sydney; the slot returned to the
controls task for a user-reported acceleration/steering issue in its separate playtest checkout.

The saved map hash is `dfd80d59b57809f95a118ec8b5313f7ca8213e0bfbbf4ee38a6646fb5664c4b0`.
There are1201 native packages: ten new, the map changed, and all1190 other packages unchanged.
Six unrelated tracked files preserve their exact hashes. `native-1/native-evidence.zip`
contains39 verified raw/source/capture/process payloads; `content-delta.json` records the
package comparison. No C++ changed or unchanged runtime suite was repeated.

## Source and geometry

[Grass Medium 02](https://polyhaven.com/a/grass_medium_02), Rico Cilliers,
[CC0](https://polyhaven.com/license). The complete 2K Blender source, declared dependencies
and publisher DirectX normal EXR are pinned by published MD5/length and local SHA-256.
Files are retained under `artifacts/environment/polyhaven-source/grass_medium_02`.

The file includes five individual static clumps plus a geometry-node scatter demonstration.
This derivative uses the five static clumps, whose original heights are 15.7–40.3 cm. It does
not evaluate or import the demonstration sphere/scatter. Four LODs retain whole connected
blades, original blade geometry, source UV coordinates and source corner-normal directions.
A deterministic hash thins the distant LODs while retaining silhouette extrema.

| Variant | Source blades | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|---:|
| A |18|714|560|478|330|
| B |46|1760|1232|717|355|
| C |27|1215|874|487|200|
| D |55|2489|1568|921|558|
| E |45|1664|767|531|417|

The authoring file is `artifacts/environment/groundcover-v1/ShoreGrass.blend`, accompanied by
20 FBX exports. Blender explicitly saved/reopened the file and checked every LOD triangle
count. Original source bytes are unchanged. Surviving UV coordinates match exactly;
reconstructed custom normals have a maximum component difference of 0.00336 from source
(variant B). This is recorded, not a claim of bit-identical normal storage.

An independent binary FBX check verifies all 20 exports: triangle counts, centimetre units,
one UV channel, one source material role, finite unit normals and source bounds within
0.000002 cm. These checks do not prove native tangents, masked edges, LOD transitions or
stereo quality.

## Material and visual evidence

The source shader contains a nested group. Its active defaults include a Value multiplier
0.49999991, specular IOR level 0.28102189, IOR 1.45 and translucency 0.30. Dead Amount and
Wetness are both zero. Native material construction must account for these values and the
inspected links; directly wiring the diffuse texture omits the source's brightness adjustment.
Unreal foliage shading is not mathematically identical to the Blender translucent shader, so
matching source parameters will still require native visual review.

`source-contact-sheet.png` is an unedited, CPU-only Blender render of the five LOD0 assets,
left to right A–E. A temporary neutral floor, camera and soft light were discarded by reopening
the saved source immediately after rendering. Four CPU threads, 48 samples, AgX, no GPU use.
The image shows distinct sparse clumps and intact narrow blades without visible rectangular
atlas patches. This is **source inspection only**, not an Unreal environment or VR visual pass.
No native visual cycle is consumed; no source correction followed this first source preview.

## MCP and failures retained

Owned Blender process 42656 was inspected before loading source, then exited after source
reopen and preview restoration. The first call arrived before the addon listened; reconnecting
to the same live process succeeded. Two inspection calls found that Blender 5.2 modifiers no
longer expose their geometry inputs through modifier IDProperties. A diagnostic also proved
`GeometryNodesInterfaceInputs` is not iterable. The final inspection uses its RNA property
inventory. Returned interface objects were recorded by name; they are not a numeric override
readback. The scatter's group-interface default density 90 is separately recorded. Individual
static clumps have no modifiers, so no uninspected scatter setting enters these exports.

Raw requests/replies, API diagnosis, source/material inspection, render settings and export
checks are in `source-evidence.zip` with per-file hashes. No C++ changes, native build,
unchanged runtime suite or package claim applies to this source-only step. Prior parked
pine/other experiment caps remain closed.

## Next

Fresh persistence is complete; do not rerun the saved placement or unchanged audit. A bounded
clear-sightline check of alpha mip coverage and actual LOD contribution remains useful for
the20m readability issue. Moving transitions and active stereo cost remain unaccepted.
The larger canopy source/material and geometry diagnosis through Blender MCP is now
[recorded separately](../2026-09-07-canopy-parity/README.md). A controlled source comparison
is next, coordinated with the controls task's native ownership. The parked EF10 pine pilot
must not receive a fourth tuning cycle.
Cliff repetition, pier/aircraft presentation and the full AAA/native90Hz/PSVR2 gates remain open.
