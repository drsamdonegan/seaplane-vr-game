# Inner-wall study: preserve weathering and correct section continuity

The saved Unreal game is unchanged at V30/canopy-v021/SurfaceV8. All **822 original bulky plants have been replaced** with the approved natural models. Both new cliff studies are unretained. NI-AAA remains active.

## Actual visual comparisons

| Retained geometry | First study | Second study |
|---|---|---|
| [Before](../../../../artifacts/islands/island_02/lagoon-wall-v001/before-inner_wall-cpu.png) | [V1](../../../../artifacts/islands/island_02/lagoon-wall-v001/after-inner_wall-cpu.png) | [V2](../../../../artifacts/islands/island_02/lagoon-wall-v002/after-inner_wall-cpu.png) |

All three images were opened and inspected. They use matching Cycles CPU settings, neutral materials and the same camera, with plants hidden only for the geometry comparison. These are supporting Blender renders, not native game acceptance. Compact reference photo6 was also inspected.

V1 reduces old relief to22% and adds unequal shelves plus finite fractures. The result looks too smooth, with artificial long grooves and straight joints; it was rejected before native import. V2 restores64% of the old relief, reduces shelf strength, varies individual bed boundaries and tapers irregular fractures. It better preserves weathering, but regular bands and existing vertical joins remain. It is not yet a sufficiently qualified replacement.

## Geometry findings and recovery

Workbench terminated Blender11212 during the before-render, before any authoring ran. Restarted Blender23196 rendered the comparison through the existing project CPU approach. The first V1 authoring attempt then caught a zero-area triangle in sector07's inherited planar closure. No candidate was saved. The failed recipe and diagnostic were preserved, and the clean retained source reopened. Planar closures were then retriangulated to their actual changed outline; the original noncap faces, UVs and material indices remain exact.

V1 source SHA256: `3a35900c5ab7c7c514b3b885632a85e0f0054ac2b2bd12e97d88d4898bf9eebf`.
V2 source SHA256: `db97c12106020fc7ea3c3eb1c19e4c1b9885b755a5257d97db3d9480a5811e86`.

Each saved840-object source was reopened and all18 terrain signatures verified. Ten sectors03..12 change; the other8 terrain meshes and all object poses remain exact. V2 changes411529 vertices, with maximum displacement1.363664m. AllZ, total triangle count and9269 shared original vertex positions stay exact. Closed winding, positive volume and positive face areas pass.

That shared-vertex check alone was insufficient: actual radial ray pairs on either side of each section join found new0.149155m and0.253449m mismatches at05/06 and09/10. The retained source at the same probes measures0.007157m and0.007996m. Nonlinear deformation of differently subdivided boundaries changes their intermediate outlines even when original guides agree. The full profile evidence is in V2 join-inspection.json. Do not import V2.

V2 also has49 plant centre-height differences above1cm, maximum0.334702m. No plant was moved, and no full five-point support, spacing, protected-prism, finite-crossing, native contact, movement or cost pass is claimed for either study. No Unreal asset, scene or selector was modified.

## Next concrete action

Correct the dense seam samples at06's leading edge and09's trailing edge to the exact adjoining coarse piecewise-linear outline, preserving shared guides and allZ. Rebuild closures and verify actual surface continuity, not just repeated vertex coordinates. Reassess whether the visible wall improvement warrants further qualification. If it does, adjust only affected plants using the existing full support/spacing/prism criteria, export a versioned native preview and inspect matched native views before retention. Avoid repeating V1's smooth shelf treatment.

After review, V2's18 saved geometry signatures were reverified. Blender23196 reopened the unchanged retained canopy-v021 source (840objects,822plants), then closed; fresh process/port absence confirmed. No editor owner or callback remains. The retained map, terrain, canopy, selectors and destination native assets were rehashed against the previous retained audit. Public package and final user environment review remain outstanding.

[manifest.json](manifest.json) pins both studies, unchanged saved-game files, and the controller archive. Failed attempts and exact requests remain in raw.zip. Scoped checkpoint verification is onD under aaa03-inner-wall-checkpoint-1. This is source investigation progress, not a retained game improvement or completion of NI-AAA.
