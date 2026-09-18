# Inner cliff fracture trial — rejected

2026-09-18; parent `2f21de19f28410d263626ad0369864bc48679e3c`.
Classification: PROGRESS through an evaluated trial, **no retained visual improvement**.
NI-AAA remains active. All 589 bulky original trees were already replaced; the 233 retained
plants remain, for 822 total. This trial preserves that work.

## Visual decision

Original photos 2/3 and compact photo 6 were inspected against fresh source and Unreal
views. The trial reduces oversized horizontal shelves in one inner wall panel. It fails
at close range: dense triangular teeth, diagonal slivers and ragged thin ledges still
read as displaced triangles rather than coherent fractured limestone. The medium view
remains repetitive. Do not extend this treatment around the island or promote it.

Matched native detail, before and rejected candidate:

![Retained shoreline detail](before-detail.png)
![Rejected fractured panel detail](after-detail.png)

Matched native context:

![Retained context](before-context.png)
![Rejected panel context](after-context.png)

The panel, detail, context, overhead and arch views were actually inspected before and
after, ten 1280 x 900 native images in total. Cameras match within Unreal. Source clay
and native lens settings differ; no cross-renderer FOV identity is claimed.

![Candidate enclosure, unchanged plants and jetty](after-overhead.png)
![Candidate seen through real arch](after-arch.png)

## Bounded development and failures

The source4 parent is a continuous mesh. The panel lies around local [0,161.16] m,
angle support -3..68 degrees and height 3..35 m, with protected root and boundary fades.
All original vertex Z and terrain below 3 m remain exact in the final trial.

| Variant | Evidence and disposition |
|---|---|
| 001 | Measured radial envelope plus irregular tilted fracture faces. Clay too spiky. Initial survey rejected missing crest samples; subsequent active support excludes them. No blend/native saved. |
| 002 | Local conforming subdivision adds 133,261 vertices / 266,522 triangles. Initial Loop fairing rejected 17 reversed child faces, so final subdivision is linear. Clay still spiky; 20 proper crossings. |
| 003 | Bounded relaxation becomes rounded/melted, losing geological character. Rejected in actual clay; geometry screen not run. |
| 004 | Adaptive refinement near 002 crossing pairs produces 43 crossings; rejected, no clay rendered. |
| 005 | Continuous normalized plane weights remove nearest-two blend discontinuities; 16 crossings remain at two tiny folded features. Parent reference pairs do not cross. No clay rendered. |
| 006 | Coherent local transport preserves those folds; finite screen has zero proper crossings. Clay warrants actual native review, which rejects its close-range appearance. Source saved/reopened/exported; native import retained unassigned, no saved candidate map. |

Final trial has 968,442 vertices / 1,936,840 triangles, a 15.96% triangle increase over
source4. The refined topology differs from source4; reports calling a deformation
`topology_exact` refer to its refined input, not unchanged parent counts. More triangles
did not solve this visual defect.

## Verification and limits

All 2,905,260 edges have two consistently wound faces. The finite crossing screen compares
every changed triangle with the complete candidate, excluding shared-vertex pairs and
coplanar containment; unchanged-only pairs were not rerun. Zero detected crossings is
not exhaustive global intersection proof. The smallest whole-mesh triangle is an
unchanged parent triangle, 1.2528e-7 m².

All 822 plant geometry/pose signatures and 338,601 actual base samples match the parent;
no changed support gaps, no newly exposed bases. The inherited 233 exposed bases remain
an open defect, not a pass. All unselected faces, positions and UVs match.

Native import matches all 1,936,840 triangles/material roles and 5,810,520 corner UVs
after V flip. Maximum normal correspondence error is 0.386294 degrees. Saved/exported
corner-to-face deviation is at most 8.000003 degrees (floating-point tolerance); the
8-degree gate was not weakened. No material or water changes were made. Existing
shoreline4 optics remain; no new optical acceptance is claimed.

The 54 source contact rays were prepared but native contacts/routes were **not run**:
the candidate was rejected visually and is not retained in a map. No candidate SaveAs,
played flight, motion, cooked performance, headset or new package claim. Static stills
do not establish these outcomes. No C++ or Blueprint changes were made.

## Persistence and continuation

Source6 is diagnostic only:
`artifacts/islands/island_02/cliff-panel-v006/DriftwoodCove_CliffPanel.blend`,
SHA256 `8c93e7bb2b209b51a1ef70c2505a30982ba2c19c58ce793b2f717e84e81e066b`.
FBX SHA256 `72ff4fbabd21c2b346648c031e435ce2415c23ed07a54f0b52d646c70f6a0c7b`.
Five native packages under `CliffPanel_V6Trial` retain the mesh and four unused importer
materials. The mesh uses the existing shoreline4/ridge materials.

The unsaved preview is discarded, saved ShoreFoot04 restored with a complete world
comparison, then canonical restored before editor close. Blender restored C26 and closed
before Unreal started. Editor shutdown closed the MCP transport before its response;
the clean-close terminal receipt and empty owner/listener inventory resolve that error.
The terminal receipts, empty owner inventory, file hashes and
full archive are in `manifest.json` / `raw.zip`. No public launcher change;
`lagoon-ripples1-1` remains the older public package.

Resume **source4 / saved ShoreFoot04**, not this rejected trial. Inspect the source
triangle directions against the detail defect, then rebuild a small coherent patch
whose topology follows a few authored bedding breaks and terminating fracture faces.
Preserve the patch boundary, roots, shore and arch. Judge the source detail camera
before broader subdivision/import. Do not repeat noisy radial displacement, general
smoothing, detached cladding or normal-gate relaxation. N70-V1 remains open, alongside
root support, beach/jetty/camp, moving review, cost and current playable delivery.
