# Continuous lower limestone relief — source63

Source41 continues verified commit `359e201c8fb5b60ab5e66ff58ee5991f7be407fe`.
The previous goal turn made concrete progress through native61 qualification.
Source63 is now **qualified for a fresh Unreal trial**, not selected as the working
base and not promoted to production. Source61 remains the working base; production
remains V35/C26. The full NI-AAA goal stays active.

The lower cliff now shows fewer regular quarter-metre facets, with the larger limestone
ledges retained. Some small contours are softer; the native material and lighting
comparison must decide whether that reads as erosion or excessive rounding. Wide-view
improvement is local. Vertical slits, blank planes, mismatched upper/left/right geology,
scan repetition, waterline streaks and the unfinished beach remain. This is not an AAA
completion claim or a current playable package.

## Actual visual evidence

All twelve source clays below were actually inspected, along with compact reference6
and source61's native foot and wide views. Cameras, lighting, material override and
render settings match across the three studies. Source clays hide vegetation; they
are supporting evidence, not Unreal acceptance evidence.

| View | Saved61 baseline | Rejected unguarded cubic | Selected guarded cubic |
|---|---|---|---|
| Foot | [baseline](baseline61-foot.png) | [rejected](cubic-foot.png) | [selected](cubic-collars-foot.png) |
| Context | [baseline](baseline61-context.png) | [rejected](cubic-context.png) | [selected](cubic-collars-context.png) |
| Right | [baseline](baseline61-right.png) | [rejected](cubic-right.png) | [selected](cubic-collars-right.png) |
| Wide | [baseline](baseline61-wide.png) | [rejected](cubic-wide.png) | [selected](cubic-collars-wide.png) |

## What changed and why

The inherited lower-wall field used piecewise affine interpolation on a 0.25 m triangular
grid. The measured geometry concentrated angle discontinuities along those cell edges.
The study replaces the relief and compression interpolation with a bicubic field on
the same samples and mesh. It changes X only, with no new vertices or triangles.

The first version introduced 84 proper crossings in five folded areas. It was rejected,
and the complete failure evidence is preserved. The selected version retains the
accepted geometry around those measured fold triangles, with a 0.3 m margin and a
0.75 m fade into the new field. It also preserves the earlier waterline repair and
fades at the support perimeter. All geometry gates remain unchanged.

| Measured grid-edge angle | Source61 | Selected source63 |
|---|---:|---:|
| Sector04 median | 6.654° | 3.312° |
| Sector04 90th percentile | 27.281° | 14.258° |
| Sector05 median | 7.242° | 3.632° |
| Sector05 90th percentile | 30.022° | 15.002° |

These measurements diagnose cell boundaries; they do not rate the whole cliff's art
quality. Curvature is redistributed within cells, so other edge angles can increase.

## Saved-source validation

- Source63 was saved and reopened through official Blender MCP. SHA256:
  `183cb536e5a6e0ba64c95412c33634199f2631ceb375aaa8f0fd3c85ccc1a829`.
  Parent61 remains exact at
  `fdf32a561ac2ee5667ab65b4111edbd88e9c4ec5334c635c4b96cf83fdd0762a`.
- Sector04 changes 103,316 vertices by at most 0.105922699 m in X; sector05 changes
  116,017 by at most 0.114700317 m. Y/Z, unused vertices, external joins, topology,
  UVs, material roles and historical metadata remain exact. Immediate61 lineage is
  identity by vertex/face/corner; `interpolated63_reference_vertices` stores that parent.
  Older `refined61_*`, `broad59_*` and `conforming57_*` metadata remain historical.
- The pair remains at 1,005,188 triangles / 502,596 welded used vertices, with 1,050
  exact shared edges. Closed winding and source/native-centimetre nondegeneracy pass.
  The full finite proper-crossing screen finds zero crossings; it excludes shared-vertex
  neighbours and coplanar containment, so it is not a global intersection theorem.
- All 877,504 declared smooth faces pass the unchanged 14-degree face-deviation limit
  and normal-encoding checks. The exported actual normals still require native verification.
- All 840 object poses, 838 other objects and 822 plants remain exact. All 822 root
  support checks pass. Tree replacement remains complete: 589 originals replaced,
  233 improved plants retained. It is not a new work queue.
- Two FBXs and actual geometry/normal/shared-edge expectations were exported. There are
  545 fresh first-hit source probes: 189 distributed, 128 focused, 120 lower/transition,
  48 shared-boundary and 60 around the five new fold transitions. No prior native
  ownership exception was copied. Native results are still pending.

No Unreal session, C++ build, Blueprint change, played flight, moving water/jetty check,
performance measurement or package update occurred in this source session.

## Restoration and next action

Canonical canopy26 was reopened clean before closing Blender24180 through the official
MCP server stop. Final engine/game owners and ports8000/9876 are empty. Canonical
map/V35/C26, both public launch selectors and seven unrelated tracked edits remain exact.
Sources62/63 and control41 are D-backed and preserved in the scoped Git/LFS checkpoint.

Native28 should inspect the canonical world, import63, verify the actual 1,005,188
triangles, 877,504 normal faces, 1,050 shared edges and all 545 fresh contacts, plus
the affected roots/routes/jetty/home scope. Compare matched context, foot, right,
detail and wide views against native61 and reference6. Explicitly select or reject63
as the next working base, judging the softer contours as well as the reduced facets.
Then continue the remaining whole-cliff, shore, water, beach, jetty, lighting, motion,
performance and playable-delivery work.

`manifest.json` records source/helper/image hashes, candidate status and preservation.
`raw.zip` retains the source41 MCP transport, inspection, failed and successful study
results, save/reopen, independent qualification and clean-close evidence.
