# New island — measured refinement of coarse ledge edges

Continuation of commit `9aded4b0`. NI-AAA remains active. The tree replacement was already
complete: 589 original bulky trees replaced, 822 plants retained. This is a local cliff
geometry pass; it does not establish full environment quality or runtime performance.

## Source diagnosis and change

Reinspected actual topology008 native detail and clay, original photo2, and compact photo6.
The reference cliffs have weathered, connected bedding; the current close wall still has
angular ledge lips, broad soft faces and smooth crest caps.

Fresh Blender MCP6136 inspected the exact source008 terrain, all 822 plant signatures and
338,601 actual base samples before editing. Its clean chart in 198..216 degrees and
24..38m contains 54,557 interior edges. Median chart edge is 0.120001m, but the steepest
surface edge is 0.934347m; 1,216 surface edges exceed 0.30m. This exposed undersampling
of steep measured relief. This pass does not resubdivide the earlier folded field.

Adaptive conforming edge splits evaluate new vertices on the unchanged source008 relief
field. The same CC0 cliff_side scan, macro envelope, mapping, amplitude and finite tree
clearance apply. A check of 1,980 existing vertices reproduces that field within 0.000008472m.
All 1,398,143 source008 vertices remain bit-exact. Two rounds target midpoint error above
0.012m or surface edges above 0.24m, stopping at parent chart edges of 0.045m. No blanket
smoothing or relaxed normal gate is used. Smaller smooth tree support and crest caps remain.

The candidate adds 19,387 vertices and 38,774 triangles (about 1.39%). It replaces 15,190
faces with 53,964; 2,781,052 outside faces retain exact positions, UVs and corner normals.
Final terrain is 1,417,530 vertices / 2,835,016 triangles. Rock has 2,631,198 triangles;
sand 13,817, ground 169,620 and seabed 20,381 remain unchanged.

After refinement, the same geographic region has 112,618 edges: maximum surface edge
0.331096m and only seven above 0.30m. These populations differ; this is geometric evidence,
not a performance measurement or visual acceptance gate. Detailed reports are in source009.

Finite geometry screen: 4,252,524 two-face, consistently wound edges and zero proper
crossings. Shared/coplanar/unchanged pairs are excluded; this is not exhaustive proof.
All 338,601 sampled root contacts have zero change and zero new exposure. The 233 inherited
exposed bases remain unresolved. Candidate seam metadata was corrected to current parent008
vertex IDs, with every geometry, UV, normal and parameter array verified unchanged.

All ten actual matched source clays were viewed. Detail shows less polygonal ledge lips and
more continuous curved transitions. Context/side improvement is modest, and arch composition
is unchanged. Broad soft faces, smooth caps, repeated motifs and outside coarse edges remain.
Source clays qualified the candidate for native review only.

Source009 saved/reopened SHA `7721d3209215ee053102ea277ae5ce39f27988ef564a79479f2a13ab36c18628`.
FBX09 SHA `764fa2da93357669625cdccc6328213611c133793ab05fba3243aecc26cdd37a`.
Export maximum face/corner normal deviation is 8.000003 degrees; the 8-degree gate is intact.
Blender restored canonical C26 and closed before Unreal15156 launched with the D-backed DDC.

`next-crest-survey.json` is a read-only locator for the next cap/shoulder inspection.
The broad 180..235-degree/above35m filter includes actual root-support faces and potentially
receding sheets; it is not an approved edit domain. Inspect the first visible sheet and
material/rim boundary in Blender before changing the rounded shoulder above the ledge tree.

## Native comparison and retained result

Panel/detail: retain a modest close-detail improvement. The prominent middle ledge above/right of the tree and adjoining bed lips have more continuous weathered profiles with less obvious large triangle faceting. The original fractured-wall pattern and upper-strip integration remain.

Context: small local edge improvements survive the textured view, but broad smooth faces, the smaller tree-support patch and rounded crest caps remain. Cool shadow lighting still differs substantially from the warm pale references.

Left/right: local ledges read more continuously without a new visible seam. Coarse edges outside this region, broad faces and repeated scan motifs remain; this is not full-wall completion.

Arch: compact enclosure, entrance feet and water access remain intact. The local wall edit has negligible impact at arrival distance. The near arch surfaces remain comparatively smooth. Water animation differs between captures; settings and materials are unchanged.

Overhead: compact lagoon, wooded rim, beach and jetty retain their composition. No large-form improvement is claimed. All 822 plant signatures and sampled root support remain exact; inherited root exposure is unresolved.

Map `/Game/SeaplaneVR/Islands/Island02/CliffTopology_V9Trial/L_Island02CliffTopology09`, SHA `69f34c28a435f7d78b5df5ec4dfa8f6e2cf2d72b4df6eedebeee285ada2b2174`, 571 actors.

All 2,835,016 native triangles and corner positions/UVs match the source.
All 44 sampled contacts pass (41 hit/3 clear), maximum error 0.000382280 cm.
All 19 depth samples/7 static route sweeps pass.
These are sampled static checks, not played arrival, exhaustive collision or measured runtime cost.

| View | Before | After |
| --- | --- | --- |
| panel | [before](before-panel.png) | [after](after-panel.png) |
| detail | [before](before-detail.png) | [after](after-detail.png) |
| context | [before](before-context.png) | [after](after-context.png) |
| left | [before](before-left.png) | [after](after-left.png) |
| right | [before](before-right.png) | [after](after-right.png) |
| arch | [before](before-arch.png) | [after](after-arch.png) |
| overhead | [before](before-overhead.png) | [after](after-overhead.png) |

Full world saved/reopened exactly, followed by fresh saved-map detail and overhead captures
actually reviewed in the same editor process. Six owned packages: mesh, four unused importer
materials and map. Only terrain mesh binding changes. All 822 plants, water/materials,
compact lagoon, shore, jetty and arch remain. Blender6136 closed before Unreal15156; all
review handles closed, canonical restored and editor cleanly closed, with empty final
owner/listener inventory. Protected priors and seven unrelated edits are verified separately
by the scoped checkpoint. No storage relocation; heavy artifacts are D-backed.

## Limitations and next action

Engine CustomDepthWorldUnits buffer/debug visualization shader still fails compilation before and after import (PCD3D_SM5/FDebugViewModePS X8000). Actual textured views inspected; clean packaged shader validation remains open. Heavy collision-export warnings also remain; no runtime budget claim.

- T4-V2: Targeted adaptive geometry reduces coarse triangular ledge lips in the measured local region. Coarse edges elsewhere, broad soft faces and repeated motifs remain.
- T8-V1: Smooth rounded upper caps and shoulders interrupt the fractured inner wall. They are now the most conspicuous local shape mismatch; inspect actual crest/root support before sculpting a coherent broken transition.
- T7-V1: The former full-height support column remains integrated; smaller smooth tree-support patch remains.
- N70-V3: 233 inherited exposed bases remain. All822 plants and338601 actual root contacts preserved without new exposure.
- N70-V5: Outer cliff, shore/jetty/camp finish, lighting, moving review, measured runtime cost and current packaged delivery remain pending. Native logs also warn about heavy collision meshes; budget acceptance is not established.
- T7-S1: Engine CustomDepthWorldUnits debug shader still fails compilation in baseline and candidate captures; clean runtime/package shader validation remains open.

Resume topology009/CliffTopology09. Address T8-V1 smooth crest caps and shoulders visible in detail/context and overhead against original photo2 and compact photo6. Inspect the actual crest topology and root support, then author a coherent broken-rock transition into the retained fractured wall. Preserve the refined ledges, root support, shore feet, compact lagoon/arch, jetty and all822 plants. Do not weaken the8degree normal gate or apply blanket smoothing/noisy displacement. Broad faces, other coarse edges, inherited roots and the full art/motion/performance/package queue remain open.

Classification: PROGRESS. NI-AAA remains active. No cold restart, moving visual review,
measured performance, headset budget, played arrival, current package or user approval
claim. Public launchers still select `lagoon-ripples1-1`.
