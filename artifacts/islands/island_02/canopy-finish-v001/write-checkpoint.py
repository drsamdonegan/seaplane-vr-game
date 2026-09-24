"""Publish continuation only after the current playable package is verified."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-canopy-surface';run=R/'gates/journey-package/runtime-canopy-surface-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');p=read(H/'package-reverified.json');e=read(A/'evidence-manifest.json');m=read(run/'metrics.json')
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED'
assert read(H/'preservation.json')['result']=='CANOPY_SURFACE_PRESERVATION_PASS'
assert read(H/'ownership-released.json')['result']=='ALL_ART_OWNERS_RELEASED'
timing='; '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+' ms' for x in m['views'])
next_action='''Progress the supporting jetty/camp finish from this delivered scene. Fresh float-height,
deck and camp views should identify the largest remaining close-detail gap in wood,
barrel paint, rope and ground contact. Read jetty-finish-v001/AUTHORING.md first: curved
barrel/rope normals are already corrected, so do not repeat that change. Inspect current
material slots, textures and density before a bounded copied material/source correction.
Keep jetty dimensions, barrels, walking/collision, motion and shore-link contracts exact.
Preserve accepted cliffs, current improved trees/wind/CanopySurface01, ShorelineForm01,
MineralBeach02, grass, sky, water level and route envelopes. Broad underwater sediment
variation and shaded crown/aliasing/shadow cost remain open. Do not repeat rejected
reflection refresh/global radiance/disconnected rocks or leaf-collapse/extraLOD/backface
normal flips. ReefBed02 remains parked at source2/3,native3/3. Integrated user/played/stereo
review is still open. NI-AAA stays ACTIVE.'''
report=f'''# CanopySurface01 — AAA52 leaf shading progress

Near leaves now have softer surface relief and fewer heavy dark outlines. Photographed
vein and colour detail remains visible. The larger forest is largely unchanged. This is
a focused improvement toward the references; NI-AAA remains active and unfinished.

[Authoring record](../../../../artifacts/islands/island_02/canopy-finish-v001/AUTHORING.md)

## Changed and preserved

Five copied near-leaf materials attenuate the scanned tangent normal to35percent before
the existing crown-normal blend. One arithmetic node, no new texture samples.18overrides
across573mature trees change; all593actor records otherwise exact.1,162plants, original
geometry/LODs/root data, masks, pigment, subsurface, wind and distant boughs remain.
Current terrain/shoreline, beach, water/Reflection10, sky, home, jetty and combat preserved.
249protected and31external files exact, full master/18tree derivatives/grass hashes exact.
No Blender asset, C++ or Blueprint changes. Source0/native1of3.

## Evidence and limits

Close, mid and canopy before/after images, unlit/bowl controls and fresh mid viewed.
The unlit control separated material colour from the heavy lit contours. Two39frame
moving sequences retained; only003/020/037 in each visually reviewed. Wind phases differ;
no claim that the full motion or LOD transitions are accepted.
Editor600frame ABAB GPU20.5506/20.59265/20.8021/21.06755ms; draws773/773/773/780.
Paired increases0.04205/0.26545ms. Last phase has7extra draws; no invariant-cost or speedup
claim. This dense editor view does not demonstrate90Hz or headset performance.

Saved by23464, reopened/verified by7096. Map SHA`{s['map_sha256']}`.
BuiltData unchanged. Five compiled assets saved. Both editor owners released.
An early fresh-launch guard caught a residual listener and correctly refused to launch;
fresh inventory subsequently cleared and the verified session launched. No overlapping
editor owners. Native clients printed a202teardown warning after both successful motion
receipts; no failed or duplicate run was hidden.

Both launchers select **D:/SeaplaneVR-Builds/new-island-canopy-surface-1/archive/Windows**.
Package SHA`{p['package_sha256']}`. Full source/cook/archive and dependency inventory
verified. Normal player/aircraft/gangway/rival startup passed. Packaged1600x900mono,
600frames/view: {timing}. No new played arrival, taxi, firing, headset or user final
visual approval. Prior archives preserved; all owners and MCP listeners released.

{len(e['entries'])}raw records and{len(e['viewed_images'])}actually viewed images retained;
every archivedSHA256 rechecked. Other captured frames are not claimed as viewed.

## Next

{next_action}
'''
(A/'README.md').write_text(report)
delivered=f'''**Delivered AAA52 / CanopySurface01 saved, reopened and packaged.**
Retained close-foliage PROGRESS; NI-AAA ACTIVE, unfinished.
[Review/evidence](../audits/new-island/2026-09-20-canopy-surface/README.md).
Five copied near-leaf materials soften heavy scanned edge relief;18overrides/573trees.
All other593actor fields exact.1,162plants, geometry/LODs/roots, textures, mask coverage,
crown shading and wind retained. No new texture samples. Source0/native1of3.
249protected/31external hashes exact; master/18tree derivatives/grass unchanged.
Accepted cliffs, shoreline, beach/water/sky, jetty, home and combat preserved.
Read canopy-finish-v001/AUTHORING.md; no C++/BP or Blender asset changes.
Close/mid/canopy pairs, unlit/bowl/fresh and3samples each of2x39motion frames viewed.
Editor600frame ABAB GPU20.5506/20.59265/20.8021/21.06755ms; draws773/773/773/780.
No invariant cost/speedup/90Hz claim. Save23464/fresh7096 verified and closed.
Map{s['map_sha256']}; BuiltData148e438f... unchanged.
Both launchers select **D:/SeaplaneVR-Builds/new-island-canopy-surface-1/archive/Windows**.
Package SHA{p['package_sha256']}; source/cook/archive/startup verified.
Packaged600frame mono: {timing}.
No played flight/taxi/firing, headset or user final approval. All owners released.
{len(e['entries'])}raw records /{len(e['viewed_images'])}viewed images retained.
Scoped proof: gates/mcp/aaa52-canopy-finish-checkpoint/checkpoint-head-verified.json.

'''
state=R/'docs/goals/GAME-STATE.md';t=state.read_text();a=t.index('**Delivered AAA51');t=t[:a]+delivered+t[a:]
a=t.index('**Current AAA52');b=t.index('**Previous AAA49',a);t=t[:a]+'**Next:** '+next_action+'\n\n'+t[b:]
t=t.replace('AAA51 gentler shoreline delivered; NI-AAA active.','AAA52 softer leaf surfaces delivered; NI-AAA active.').replace('The current AAA51 archive below','The current AAA52 archive below');state.write_text(t)
prompt=f'''Continue NI-AAA from CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the single NEW-ISLAND block
in GAME-STATE.md. User accepts cliffs/island/jetty; wants beautiful trees, beach and water
around a compact cosy lagoon with a navigable natural rock arch. References not to scale.

Latest AAA52 CanopySurface01 delivered; prior turn PROGRESS. Verify
gates/mcp/aaa52-canopy-finish-checkpoint/checkpoint-head-verified.json before work.
Read canopy-finish-v001/AUTHORING.md and2026-09-20-canopy-surface audit. Source0/native1.
Map{s['map_sha256']}; package{p['package_sha256']}.
Both launchers: D:/SeaplaneVR-Builds/new-island-canopy-surface-1/archive/Windows.
All owners/listeners released. Fresh inventory before launch; one GPU owner, serial MCP.
Only official Blender/Unreal MCP for scene/asset mutation. Preserve31unrelated pinned
files including combat; do not reset or stage them. New large source/control/audit and
native asset namespaces MUST have D-backed junctions before writing/importing.

Full source is shoreline-form-v001/DriftwoodCove_ShorelineForm01.blend,
SHA{s['source_sha256']}. Historical trees/grass there are proxies. Actual18TwigContinuity
tree derivatives and BeachTufts02 remain separately authoritative. Never reimport bulky
trees. Current near-leaf overrides now use CanopyFinish_V1Trial; distant bough materials,
leaf mask, pigment, crown-normal blend and wind unchanged. ShorelineForm01 terrain/water, MineralBeach02 dry
sand and RegionalSky01 remain active.693stone heights follow the revised shoreline.

{next_action}

Do not complete the goal on this local shading pass. Keep current sources, saved assets,
package, stage/next action, owners and evidence synchronized after retained progress.
'''
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text(prompt)
with (H/'AUTHORING.md').open('a') as f:f.write('\n\n## Verified delivered checkpoint\n\n'+delivered+'**Next:** '+next_action+'\n')
print('Durable state, resume prompt, authoring and audit updated')
