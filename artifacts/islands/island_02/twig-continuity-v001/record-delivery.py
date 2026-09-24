"""Publish durable handoff only after current native/package/preservation proofs exist."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-twig-continuity'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
saved=read(H/'saved-manifest.json');package=read(H/'package-reverified.json');preserve=read(A/'preservation.json');evidence=read(A/'evidence-manifest.json');motion=read(A/'final-motion.json');metrics=read(R/'gates/journey-package/runtime-twig-continuity-review-1/metrics.json');geometry=read(H/'geometry-summary.json')
assert saved['result']=='TWIG_FRESH_EDITOR_VERIFIED' and package['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED' and preserve['result']=='TWIG_PROTECTED_STATE_VERIFIED'
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED'
assert read(H/'launcher-dry-runs.json')['result']=='BOTH_CURRENT_LAUNCHER_DRY_RUNS_PASS'
timings=', '.join(f"{x['view']['name']} {x['statistics']['GPUTime']['median']:.4f} ms" for x in metrics['views'])
inspected=sum(x['actual_viewed'] for x in evidence['images'])
text=f'''# TwigContinuity01 — retained foliage refinement

2026-09-20. Parent a34a9500 (ShelfFairing01). **PROGRESS; NI-AAA remains active.**
The user's accepted cliffs, compact lagoon and barrel jetty are preserved. This revision
cleans up isolated branch fragments in the improved trees; it does not claim final AAA art.

## Visible result

The conspicuous twig floating in the upper-left sky of the matched close view is gone.
Several smaller slivers are also absent. Full leaf coverage, bark and broad canopy shape
remain. A thin upper-right twig remains; leaf-edge noise and overall LOD transitions are
still open. Only three samples from each native camera sequence were inspected.

Before:
![Original close foliage](aaa34-before-leaf-1-leaf_close.png)

After:
![Cleaned close foliage](aaa34-twig-leaf-1-leaf_close.png)

Current packaged island:
![Packaged aerial](packaged-whole_island.png)

[Native canopy camera motion](canopy-motion.webp): {motion['frames']} sparse actual frames,
{motion['duration_ms']/1000:.3f}s. Lossless export checks every frame's pixels and duration.
This is monoscopic editor camera movement, not full-rate gameplay or stereo footage.

## Source and native change

The separate CrownLOD01 source and all mature derivatives were inspected via Blender MCP.
Runtime trees do not come from the historical proxies in the whole-island source.
Native camera projection identified Crown_B01 instance9 / source triangle17149 as the
prominent offender. Surface proximity joins intersecting branch shells; a vertex-only
distance method was rejected. Conservative sampling removes77 isolated leaf-free groups,
249 near and231 far branch triangles per prototype, retaining every leaf/bark face.

18 source derivatives were saved, reopened, exported at4LODs and imported into separate
native copies. Counts are258427/9891/8116/8116. Every remaining source attribute is exact;
{geometry['source_native_triangle_corners_verified']:,} native triangle corners were verified:
position error0cm, UV error at most{geometry['maximum_uv_error']:.9g}, packed-normal angle
at most{geometry['maximum_normal_angle_deg']:.6f}degrees (existing1degree tolerance).
The two independent matchers agree; scalar/vector normal summaries differ by at most
0.000358degrees. An initial exact-summary comparison was corrected, not an import defect.

The initial A01/B04 pilot did not include the visible B01 offender and was restored before
full rollout. One CrownLOD01 orphan defined an outer bound: verification caught shrinkage;
adding1.03167724609375cm to positiveY bounds extension restores the original box/sphere.
Other copies use the same guarded original-envelope check. Screen sizes and native bounds
stay exact, so this cleanup does not intentionally shift culling or LOD selection.

Only18mesh bindings change across573 mature trees. All593 actor records otherwise match;
589 small plants,1162 total poses/custom roots,22 material graphs, body/build settings,
collision, current shore/water/Reflection10, jetty, home island and controls remain exact.
135 protected asset/config hashes and all7 unrelated edits pass. No C++/Blueprint changes.

## Persistence and package

Saved editor{saved['save_pid']}; fresh editor{saved['pid']} reverified all18 new packages and
world scope. Both closed. Map SHA256 `{saved['map_sha256']}`.
BuiltData `{saved['built_data_sha256']}` remains exact. Original source files and map rollback
are retained; each new source/native hash is in the [saved manifest](../../../../artifacts/islands/island_02/twig-continuity-v001/saved-manifest.json).

Both launcher selections point to `D:/SeaplaneVR-Builds/new-island-twig-continuity-1/archive/Windows`.
Previous ShelfFairing archive remains. Source/build/cook/IoStore/archive rechecks, runtime
startup contract, four requested camera poses and both launcher dry runs pass.
Package manifest SHA256 `{package['package_sha256']}`.

600 stationary monoscopic frames per view at1600x900 D3D11/SM5 onRTX3070:
{timings}. Close foliage still exceeds the 11.11ms budget even in this mono diagnostic;
optimization remains open. These observations are not an ABAB improvement measurement or90Hz headset test.
No flown arrival, docking, input, stereo or user visual approval is claimed. An initial
Windows file-open error delayed restoration of the prebuild FileOpenOrder logs; after
the packaged process exited, the same bounded restoration passed all7 exact hashes.

Evidence archive: {len(evidence['entries'])} raw entries, {len(evidence['images'])} images;
{inspected} actually inspected. The manifest identifies each viewed image and hashes all
entries. Uninspected frames/camera-proof screenshots are retained without visual claims.

## Resume

Read [GAME-STATE](../../../goals/GAME-STATE.md), then
`artifacts/islands/island_02/twig-continuity-v001/AUTHORING.md`.
Do not recreate existing source/native destinations or repeat this accepted cleanup.
Next inspect the current packaged lagoon entrance/waterline against the exact references,
then make a bounded, cause-driven correction to the known arch-water band if identified.
Keep accepted cliffs and the latest tree/beach/shelf passes. Fine leaf/branch/LOD continuity,
angular shoreline stones and gravel uniformity, faint shelf variation, integrated moving
arrival and final user/headset review remain open. Reinspect actual pixels before choosing
the next art change; do not repeat unchanged historical water controls.
'''
(A/'README.md').write_text(text,encoding='utf-8')
state=R/'docs/goals/GAME-STATE.md';old=state.read_text(encoding='utf-8');start=old.index('**Current AAA-34 /');end=old.index('**Previous AAA-33 /',start)
block=f'''**Current AAA-34 / TwigContinuity01, from verified a34a9500.**
Previous AAA-33 PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-20-twig-continuity/README.md).
77 isolated leaf-free twig fragments removed from all18 mature source prototypes:
249near/231far triangles each.573 trees use the new copies; every leaf/bark face and
remaining source attribute retained. New LOD counts258427/9891/8116/8116.
Prominent upper-left floating twig is absent in matched close pixels; upper-right thin
twig and fine leaf/LOD artifacts remain. Broad canopy/aerial coverage preserved.

H=twig-continuity-v001; native TwigContinuity_V1Trial; read AUTHORING.md.
18 derivatives saved/reopened/exported via Blender MCP.15,365,700 native triangle corners
verified, positions0cm/UV<0.000000052/normal<0.389degree. Original bound shrink caught and
restored; screens/build/default materials/body/collision exact.22material graphs unchanged.
Only18mesh bindings differ across593actors; all1162placements/customroots/shore/water/
Reflection10/accepted cliffs/jetty/home/controls exact.135protectedhashes/7unrelated edits exact.
Initial pilot restored before full rollout; matcher-summary/bounds recovery documented.

Save{saved['save_pid']}/fresh{saved['pid']} verified and closed. Map{saved['map_sha256']}.
BuiltData148e438f... exact; all prior source files retained. Separate source derivatives
and new packages pinned in saved-manifest.json.42before/44after native motion frames;
only3samples per sequence inspected.13.413s candidate animation preserves pixels/timing.
Packaged600-frame GPU: {timings}.
Close foliage exceeds11.11ms in mono; optimization remains open. No controlled ABAB this
pass; these observations do not establish90Hz/headset/flight approval.

Both launchers select **D:/SeaplaneVR-Builds/new-island-twig-continuity-1/archive/Windows**.
Prior ShelfFairing archive retained. Current source/cook/archive/startup/launcher checks pass.
Package SHA{package['package_sha256']}.
Evidence{len(evidence['entries'])}raw entries/{len(evidence['images'])}images/{inspected}actually inspected.
No live GPU owners/listeners. Scoped checkpoint verification separate; NI-AAA stays active.
Next: fresh packaged entrance/waterline reference review, then diagnose the known arch-water
band against actual geometry/depth/reflection; make a bounded correction only from a proven
cause. Preserve cliffs and latest foliage/shelf. Do not repeat unchanged historical water
controls or recreate this cleanup. Fine leaf/branch/LOD continuity, angular stones/gravel
uniformity, faint shelf variation and integrated played/headset/user review remain open.

'''
state.write_text(old[:start]+block+old[end:],encoding='utf-8')
prompt=R/'docs/goals/NEW-ISLAND-PROMPT.md';old=prompt.read_text(encoding='utf-8');start=old.index('Current continuation:');end=old.index('```text',start)
intro='''Current delivered checkpoint: **AAA-34 TwigContinuity01**, over ShelfFairing01,
StoneDepth01 and FoliageNormals01. Read the first GAME-STATE block and
`artifacts/islands/island_02/twig-continuity-v001/AUTHORING.md`. All18 mature prototypes
now remove only isolated leaf-free twig fragments, preserving canopy coverage and all
plant positions. Map391f9adf... saved/fresh-reopened; current package
new-island-twig-continuity-1 verified and selected in both launchers. Prior package/source
remain. Next inspect entrance/waterline and diagnose the known arch-water band from actual
geometry/depth/reflection. Preserve accepted cliffs and the latest tree/beach/shelf passes.
Do not recreate existing destinations or repeat unchanged historical controls. Goal ACTIVE;
remaining foliage/shoreline defects and final played/headset/user review are in GAME-STATE.

'''
prompt.write_text(old[:start]+intro+old[end:],encoding='utf-8')
print('AAA34 delivery and durable resume documents updated')
