# Fitted natural crown family — 2026-09-14

**Progress, not retention or AAA acceptance.** Five natural tree variants were authored,
imported and compared on 67 existing broadleaf_a placements. They replace angular solid
foliage with fine leaves, but expose more bare ground and appear too bright among the
remaining canopy. The aerial GPU increase is substantial. Keep CrownFamily_V1 unassigned;
improve crown fullness, colour and distant-detail efficiency before a broader rollout.

The saved map remains `06228492149f979a86462e02fd55dab974677d1a8be6a1b9c0aea9484193e886`:
Massing_V25, Surface_V6, Water_V5, canopy-v013, 12 retained Crown V2 trees and 810 coarse
plants. The compact lagoon, natural arch, jetty, home island and all 822 placements remain.

## Source and import

- Source `crown-family-v001/DriftwoodCove_CrownFamily.blend`, SHA256
  `4479f765eba32658048182da4964c4542db068a1822a1e46dfc57aae711ff616`.
- Five root-preserving yaw/scale fits of the retained Crown V2 source, inside the original
  a01–a05 prototype envelopes with a 0.985 margin. Existing evaluated triangle topology,
  material indices and UV corners preserved; custom normals transformed with the fit.
- Groups contain 17, 14, 11, 14 and 11 trees. The other 755 plants include the 12 retained
  natural crowns. No planting transform, terrain or source texture was changed.
- Each variant has four authored LODs: 258,676 / 130,013 / 67,088 / 29,328 triangles.
  Source family and LOD renders were inspected. Distant LODs visibly enlarge leaf shapes.
- Twenty FBX/source and native correspondence checks pass. Native positions match exactly;
  maximum normal angle error is 0.389918 degrees. Imported UVs, materials, all-LOD bounds,
  no collision, explicit asset saves and source clean reopen were verified.
- Five native meshes and three materials saved under
  `/Game/SeaplaneVR/Islands/Island02/CrownFamily_V1`; no map assignment retained.

## Native views and a recovered diagnostic failure

`views-1` failed after a notifying `override_materials` array update reran the foliage
Blueprint construction script. The live HISM was replaced, invalidating the old pointer.
The original failure and one baseline image remain in raw evidence. Readback confirmed
only the five trial actors differed and every saved package was unchanged. Explicit reload
restored the complete original scene, not merely the home island.

The corrected binding clears the material array with `PropertyAccessChangeNotifyMode.NEVER`
and uses public `SetMaterial` calls, followed by same-pose HISM refresh. It checks live
component identity, exact override-array length, every instance pose, transformed bounds
within 0.1 cm and six native face-box queries for every affected instance (402 per stage).
Full scene and package restoration is verified before explicitly reloading the saved map.

`views-2` completed six images in 99.09 s and restored/reloaded cleanly. Aerial and waterline
comparisons are useful; its close camera was inside a neighbouring coarse crown.
`views-3` moved back to 35 m but the target remained partly obscured. `views-4` raised the
same camera to 25 m above the target root and provides the useful near oblique comparison.
All three corrected runs passed restoration and clean reload. No neighbours were hidden.

| Original saved population | Temporary family |
|---|---|
| ![Baseline aerial](baseline-aerial.png) | ![Family aerial](family-aerial.png) |
| ![Baseline lagoon wall](baseline-waterline.png) | ![Family lagoon wall](family-waterline.png) |
| ![Baseline raised near view](baseline-close.png) | ![Family raised near view](family-close.png) |

The native comparisons show a finer silhouette but less continuous crown coverage and
bright lime foliage against the remaining coarse trees. The scene is still far from the
reference's dense wooded rim. Hard shadow shapes, shore transitions and other previously
recorded environment defects remain. Source previews are supporting evidence only.

## Desktop cost

Each view used six balanced 240-frame stages, keeping 230 frames per stage after edge
trimming. All 822 plants remained visible with automatic foliage LOD. Bounds and spatial
queries were verified for each binding, restoration and subsequent reload. The updated
multi-group analyzer also revalidated the prior twelve-tree aerial report.

| Candidate minus baseline, paired median ms | Pair 1 | Pair 2 | Pair 3 |
|---|---:|---:|---:|
| Aerial total GPU | +2.48165 | +2.63040 | +2.60260 |
| Aerial base pass | +1.36440 | +1.35420 | +1.36800 |
| Aerial prepass | +0.88785 | +0.88470 | +0.89090 |
| Raised near total GPU | +0.34930 | +0.40200 | +0.04425 |
| Raised near shadow depth | +1.68860 | +1.68760 | +1.68765 |

Aerial candidate GPU medians are 10.58205–10.65010 ms. Aerial draw calls increase by 24;
raised near draw calls increase by 41. Individual pass medians are independent measurements
and should not be summed to reconstruct total GPU time. These are RTX 3070, D3D11 SM5,
monoscopic editor diagnostics, not packaged, played, smooth motion, stereo or PSVR2 proof.

## Continuation and storage

Next: prototype a fuller, less bright crown with much cheaper middle/distant LODs on one
family member before rebuilding all five variants. Inspect reference canopy coverage and
the retained natural source. Consider source-baked bough/cluster cards that preserve crown
volume; measure alpha overdraw and total GPU rather than assuming lower triangle counts
are faster. Keep the 67-tree trial and all 822 placements as the comparison control. Do
not repeat unchanged timings, replace all plants blindly, or restart the accepted arch.

Both owned processes are closed: Blender 17316, Unreal 25948. No MCP listener remains.
Public source, new native and this new audit directory use verified D-drive junctions.
New LFS hash buckets for the 41 source binaries also use D; no prior cache or archive
was relocated or deleted. An attempted old-archive cleanup was rejected before execution.

`raw.zip` and `archive-verification.json` preserve source operations, native geometry,
failures, corrected controls, images, CSVs, scripts, owner closures and exact asset pins.
The public launcher still selects the older package. NI-AAA remains active.
