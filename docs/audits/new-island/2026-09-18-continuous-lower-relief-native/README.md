# Native63: continuous lower-cliff relief

Source63 is selected as the next art working base. The close lower wall has fewer
regular cell facets than61, with the larger ledges still readable. The wide-view gain
is modest, and the complete lagoon remains substantially below the reference target.
This is local progress, not final AAA approval or a playable release. Production stays
V35/C26. The tree replacement remains complete:589 originals replaced,233 retained,
822 plants preserved.

Native28 continued source41 at verified Git6eeeb917804bf5fb31afeefaff3288095d7d3c27.
Unreal11888 was the sole engine owner. Official MCP discovery, inspection, import,
preview, checks, captures, exact restoration, archival/removal and closure completed
serially. Blender was not opened. Final process/8000/9876 inventories are empty.

## Actual visual comparison

All ten fresh before/after views, all five prior61 views and compact reference6 were
actually inspected. Recorded camera positions and targets agree across all five views;
FOV was not independently measured. Images are actual editor captures, not renders
generated from the references.

| View | Prior61 | Current63 | Finding |
|---|---|---|---|
| Cliff foot | [61](prior61-foot-native.png) | [63](after-foot-native.png) | Lower cell triangles less apparent; larger horizontal shelves retained. |
| Context | [61](prior61-context-native.png) | [63](after-context-native.png) | Small local gain; left blank plane and coarse right cliff remain conspicuous. |
| Whole lagoon | [61](prior61-wide-native.png) | [63](after-wide-native.png) | Modest change; scene still lacks the reference's coherent large fractured strata. |
| Right transition | [61](prior61-right-native.png) | [63](after-right-native.png) | Lower faceting reduced; abrupt detail-scale transition and vertical slit remain. |
| Detail | [61](prior61-detail-native.png) | [63](after-detail-native.png) | Smoother small contours, with visible sharp large ledges; thin repetitive bedding remains. |

The small-contour softness is accepted only as a local working-base tradeoff. Do not
generalize this into broad smoothing of the rock. The upper/left blank faces, coarse
right neighbour, repeated narrow ridges and scan motifs, straight vertical cuts,
waterline streaks and unfinished beach still need work. No visible spike or hole was
found in the inspected collar transitions; this is limited to the reviewed views.

## Source and native evidence

- Source63 SHA256:183cb536e5a6e0ba64c95412c33634199f2631ceb375aaa8f0fd3c85ccc1a829.
  Parent61:fdf32a561ac2ee5667ab65b4111edbd88e9c4ec5334c635c4b96cf83fdd0762a exact.
  [Source study and qualification](../2026-09-18-continuous-lower-relief-source/README.md).
- Actual imported pair:462050+543138=1005188 triangles,502596 welded union vertices,
  1050 shared edges, closed and oppositely wound. Positions/triangle sets exact.
  No increase in triangle count versus61.
- 877504 declared normal faces/2632512 corners pass the unchanged1degree correspondence
  limit; maximum error0.38222722954degrees. Source14degree limit and geometry gates
  unchanged. The source finite intersection screen excludes shared-vertex neighbours
  and coplanar containment; no global nonintersection theorem is claimed.
- 545 first-hit probes pass, maximum position error0.00176820045cm:317distributed/focused,
  24refined_lower,12waterline_repair,24new_broad_wall,24waterline,24lower,12right,
  48shared_boundary and60fold_transition.
- CHECK1 failed owner for lower63-SM_Island02_Sector_05-lower-0. Complete fresh diagnosis
  found exactly one mismatch. Independent intersections against all18 current source
  arrays proved exact coincident05/06 triangles at parameter0.5000105942911286 and the
  same first point. Native proof found both exact float32-centimetre triangles in the
  actual meshes. CHECK-interface-2 permits only this pair on this ray;544 owners remain
  unique. All rays, points and2cm tolerance are unchanged. Original ray/export files,
  failed result and fresh proofs are retained; no earlier exception was copied.
- 822 native root controls,7 static route sweeps,16 jetty contacts pass. Home529actors/
  1697packages and41 destination actors preserved. `water_valid=false` in static editor
  is not dynamic water or jetty evidence. No flight, moving footage, timing or PSVR2
  performance was measured this turn.

The full canonical world was restored. Six imported63 packages were SHA-archived under
the source's `native-packages` folder, checked for external referencers and removed
through Unreal. All2778 prior packages and canonical map SHA
cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1 remain exact.
V35/C26,parent61, both old launch selectors and seven unrelated tracked edits remain
exact. CLOSE ended with a transport ReadError while Unreal exited normally; LogExit
and empty process/listener inventory verify closure. It was not retried.

Editor near-zero tangent/binormal warnings and CPU-access warnings are retained in raw
logs. This editor inspection does not establish cooked runtime behaviour. No C++ or
Blueprint changes, package launch, foreground-readiness retry or final approval occurred.

## Next action

Source42/study64 starts from qualified63. Address whole-wall coherence: map the broad
upper/left panels and coarse right transition to their source sectors, then study
larger irregular fractured beds with sharp undersides and varied depth. Compare broad
context/wide clays with reference6 before dense remeshing or import. Do not spend another
pass solely refining the lower grid. Preserve source lineage, external joins,822plants,
arch/jetty/routes and existing geometry/normal/contact limits. Full NI-AAA still includes
shore/water, beach/jetty, lighting, moving review, performance and a current playable
package. GAME-STATE owns the live queue.

`manifest.json` records sources, fifteen actual images, reference, restoration and raw
receipts; `raw.zip` preserves native28 tools, requests, outputs and logs. Scoped Git/LFS
verification receipts are in `gates/mcp/aaa03-cliff-cage-native-28`.
