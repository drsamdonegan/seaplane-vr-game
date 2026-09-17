# Whole-wall coherence study64 — rejected prototypes

Source42 continues native28's qualified source63 working base. The accepted tree
replacement remains complete:589 original bulky trees replaced,233 retained,822 plants.
No island source or native asset changed in this study. Full NI-AAA remains active.

## What was learned

The context view spans sectors04/05/06; the wider lagoon view is dominated by06..10.
Further edits confined to the earlier04/05 lower patch cannot make the whole wall
coherent. A read-only59x41 ray survey establishes this attribution, but is not a
native visibility or image-quality test (its40mm field of view differs from24mm clays).

Twelve actual source-clay images were reviewed:baseline63 and three prototypes,
each at context/wide/right. All use the same temporary14-degree-bounded prototype
normals, neutral clay,24mm camera and fixed lighting. Plants are hidden for these
renders only. These are source comparisons, not Unreal images or final normal proofs.

| Study | Visual decision | Geometry decision |
|---|---|---|
| baseline63 | Broad blank planes, coarse right/back wall, seams and slits remain. | Broader unchanged-source screen passes all10 units covering11 sectors;822 roots pass. |
| beds-a | Rejected:large continuous shelves look artificial. | Not qualified. |
| fractured | Rejected:smaller uneven beds still read as continuous ribbons. | Not qualified. |
| scan-beds | Better surface coherence in clay; seams/coarse regions/softness remain. | Rejected:3262 proper crossings and74 failed root controls. |

The scanned field reuses the existing CC0 PolyHaven cliff_side displacement at two
unequal scales with broad offsets. Its provenance and hash are recorded locally.
All candidateZ coordinates and unused vertices remain exact. Shared used vertices
remain exactly coincident across affected and unaffected source meshes. Those facts
alone do not establish valid surfaces:the source crossing and root checks fail.

## Geometry diagnosis and limits

The unchanged63 baseline passes the same finite within-unit crossing screen with
zero crossings, zero precision/collapsed faces, closed/oppositely wound topology
and all822 root controls. Units are04/05 as their existing paired exterior plus
the other nine changed sectors individually. The3262 study failures are introduced
by its shaping; they are not pre-existing failures of that baseline screen.
This finite screen excludes shared-vertex neighbours and coplanar containment;
neither baseline nor candidate was proved free of every cross-sector intersection.

Four analysis-only attempts to obtain a connected exterior all failed topology:

| Method | Edges without incidence two | Incorrect winding |
|---|---:|---:|
| Remove2479 exactly opposite triangle pairs |96|0|
| Remove faces whose vertices all occur on both neighbours |394|395|
| Initial historical cap classification |10533|8695|
| Mixed exact-pair/historical classification |2105|2105|

These arrays are diagnostic failures, not repaired meshes. Historical sections have
different refinement and cap histories. In particular, guessing that every dense
section's last918 faces are its two caps is invalid for07/08. The later classification
also fails and must not be used for a save/import. No connected-exterior crossing
screen ran because none of these topology checks passed. Do not remove more faces
merely to silence crossings or reinterpret these results as successful cap repair.

The original point-radius tree guard is insufficient. Canonical ray casts recovered
the complete triangles supporting all822 plants at their centres and four nearby
feet (4110 probes), including tied top hits:5111 unique support vertices. Preserve
those whole faces, with a smooth surrounding fade, and then recheck actual first-hit
heights/normals/relief; point preservation alone does not protect tree support.

## Continuation

Keep63 as the next art working base. Production remainsV35/C26. Do not rerun these
rejected prototypes unchanged or repeat the completed tree replacement.

The next whole-wall study must use a deformation/refinement strategy that preserves
the closed section surfaces and their joins. Start from the actual current mesh
topology and verified cap lineage; avoid coordinate-only or face-order guesses.
Protect full tree-support faces. Prove source geometry before saving/exporting,
then compare all three views with compact reference6 and the latest native63 views.
Fresh native contacts, normals, roots, route/jetty/home checks and moving evidence
remain required for a future accepted candidate. No native29 is started here.

## Preservation and handoff

Every temporary render restored saved63 clean. CanonicalC26 was then reopened clean
and Blender14496 closed through official MCP. Final engine/game processes and8000/
9876 listeners are empty. Unreal was never opened. Parent63, canonical source/map,
old launch selectors and seven unrelated tracked edits remain byte-exact. No source
blend, native import, package, played flight, performance or final visual acceptance
is claimed. Source42 raw receipts and study64 files are hash-manifested.

See `manifest.json`, `raw.zip` and the source64 decision/geometry reports for exact
provenance and limitations. The studies and failed diagnostic arrays are retained
so the next task can avoid repeating them.
