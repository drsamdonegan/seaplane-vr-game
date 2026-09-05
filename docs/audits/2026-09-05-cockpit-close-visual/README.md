# Close cockpit visual candidate

Retained **cycle 3**, after three bounded Blender MCP build/save/reopen and fixed-light CPU review cycles. This is separate visual source for later Unreal import. The runtime boarding source, collider, controls and input assets remain unchanged.

![Retained pilot view](cycle-3/preview-pilot.png)

![Retained three-quarter view](cycle-3/preview-quarter.png)

The retained pilot view has a tapered rubber grip on a metal stem, a left throttle lever and track, bevelled metal instrument bezels, normally oriented dial typography, labelled static toggles, a painted panel, visible panel stays, a stick pedestal and traction plates. The coaming stitches follow its saved sloping surface. The three-quarter view shows the retained seat, softened seam contrast and visible mounting pieces. Broad lining and side pads remain simple, material wear is limited, and the original windscreen/exterior remain unchanged. This is an improvement over the blank panel and block controls, **not AAA finish or a functional instrument/control test**.

Cycle 1 exposed a diagonal smooth-normal seam on the panel, overly rectangular grip and floating trim. Cycle 2 corrected those defects using flat cap normals, a tapered grip profile and source-bound coaming stitching. Cycle 3 adds visible support/mounting pieces and foot plates. No fourth cycle was performed. All three images/source versions are retained; the selected source is `cycle-3/S21_CloseCockpit.blend`.

## Frozen identities and verification

- [candidate.json](candidate.json) is the selected visual handoff, including source/export hashes, material-role counts and exact source grip/seat references.
- Selected blend SHA256: `14f1df48dbc5cf968049a86d6c9a17528c28e14c7372756796ece14578ae0938`.
- Frozen boarding blend SHA256 remains `a520d159234a16e2ba83bd37415b73d46cf905f7403136ddd9f5f90aae92ede9`; all **168** payload hashes in its artifact manifest were checked unchanged.
- Saved candidate retains **79 objects**, all object transforms/parents/custom scalar properties, and **74 unselected objects** exactly. There are still **28 baseline render identities**; only `Stick`, `Throttle`, `Panel`, `CockpitWell` and `Seat` receive visual mesh/material changes. No added query collision, altered UCX, sockets, boarding anchors or handedness change.
- Stick grip remains source `(130, 0, 73)` cm. Its frozen socket is `(130, 0, 30.0000019073)` cm and its object origin remains `(130, 0, 52.4999961853)` cm. These are distinct references. Left throttle grip/origin remains `(120.0000076294, 45, 55)` cm.
- Full aircraft bounds remain source cm `[-415,-525,-55]` to `[410,525,330]`.
- [export-verification.json](cycle-3/export-verification.json): exact parsed FBX vertices, triangle winding, material indices, named slots, cm/axis metadata and corner normals checked; **33 corruption controls rejected**. Largest serialized/export-array normal angle is about `0.00000171°`. This verifies source serialization, not Unreal shading.
- The initial verifier assumed the wrong FBX axis sign. It was corrected against the installed exporter and the already verified boarding FBX: Up `Z+`, Front metadata `X-`, Coord metadata `Y-`, with actual source rows still X forward/Y left/Z up. The first verifier source is retained. No geometry was changed for this correction.

## Derivative import handoff

[exports.json](cycle-3/exports.json) binds five separate FBXs. Each has exactly one canonical Model and Geometry name, identity FBX transforms, and **part-local centimetre vertices**. The JSON gives the preserved part origin in source-root, Unreal-root and Unreal-Hull-relative frames. Each file has its own exact expected vertex/triangle/material/normal NPZ for native readback. Import into new derivative packages; do not overwrite the original recovered or boarding packages or reuse their unchanged-geometry proof.

| Part | Triangles | Used material sections |
|---|---:|---:|
| CockpitWell | 13,328 | 5 |
| Panel | 9,697 | 5 |
| Seat | 3,512 | 2 |
| Stick | 1,736 | 3 |
| Throttle | 392 | 2 |
| Five changed parts | **28,665** | **17** |

The entire saved aircraft has **63,501 render triangles**, an increase of **15,661** over the 47,840-triangle baseline. These five exports contain **one close-detail LOD and no UV layers**. Lower LODs, material batching/baking, draw calls and PSVR2 stereo cost remain unmeasured. Do not treat the triangle count as a performance pass.

The eight `M_Cockpit_*` material roles are `PanelPaint`, `InteriorPaint`, `Leather`, `Steel`, `Dial`, `Markings`, `Red`, and `GripRubber`. Their linear base colors, metallic/roughness values and Blender procedural variation are in [the selected configuration](source-versions/cycle-3-visual.json). Bind by slot name, not index. The Seat FBX retains an unused Markings slot; its only used roles are Leather and Steel. An importer may prune that unused slot. The selected handoff gives exact per-role triangle counts.

Blender material nodes do not become equivalent Unreal materials through FBX. Recreate the named material roles through Unreal MCP, then inspect the actual native result. The five meshes remain noncolliding visuals. The static pedestal/track belong to CockpitWell; the lever/grip belong to Throttle; the stays belong to Panel. The left throttle is already corrected: do **not** apply another -90 cm Unreal Y shift.

The dial labels/ranges and needles are illustrative static geometry. Toggles, the red grip button and the lever track are decorative; no live instrument values, switching, calibration, movement or input binding are implemented here. Existing query collision deliberately excludes panel, seat, lining and controls. This visual work does not resolve physical obstruction or hand/seat clearance around the new detail.

## Reproduction and review scope

`run_mcp.py` enters Blender through the existing official Blender Lab MCP client. `author_cockpit.py` reads the frozen boarding source and builds only the five visual parts. `export_visual.py` creates isolated export copies and reopens the selected source afterward. Exact author/config snapshots for every cycle are under `source-versions/`. Arial is converted to geometry during authoring; the installed font's SHA is recorded, and no font binary is redistributed.

The saved CPU review scenes scale the presentation from centimetres to metres for physical light energy; these transforms are absent from the source blend. Both views use the same two area lights, 1200×900 output, Cycles CPU, 24 samples and four threads across all cycles. Their camera/light values and image hashes are recorded next to each PNG. No Unreal calls, G changes, runtime tests or headset checks were made in this task.
