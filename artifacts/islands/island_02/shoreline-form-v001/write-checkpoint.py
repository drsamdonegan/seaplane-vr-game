"""Publish durable NI-AAA continuation after the current playable delivery is verified."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-shoreline-form';run=R/'gates/journey-package/runtime-shoreline-form-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');p=read(H/'package-reverified.json');e=read(A/'evidence-manifest.json');m=read(run/'metrics.json')
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED'
assert read(H/'preservation.json')['result']=='SHORELINE_FORM_PRESERVATION_PASS'
assert read(H/'ownership-released.json')['result']=='ALL_ART_OWNERS_RELEASED'
timing='; '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+'ms' for x in m['views'])
next_action='''Progress the canopy appearance from the current delivered scene. Compare beach-to-rim,
close leaf and aerial views against compact references1/4/6; inspect current leaf coverage,
branch silhouettes and shaded foliage response before choosing one bounded correction.
Read twig-continuity-v001, leaf-polish-v001, leaf-shade-v001 and canopy-wind-v001 AUTHORING
where present. Keep the improved tree prototypes; never bring back old bulky tree proxies.
Preserve ShorelineForm01, MineralBeach02, accepted cliffs, grass, water level and all
route/jetty envelopes. This shoreline pass is locally improved; do not spend another turn
repeating the same slope or gravel-brightness tweak. Broad underwater sediment still
needs reference-like variation, but reflection refresh/global radiance and disconnected
submerged-rock trials remain rejected; ReefBed02 stays parked at source2/3,native3/3.
Foliage aliasing/shadow cost, jetty/camp finish and integrated user/played/stereo review
remain open. NI-AAA stays ACTIVE.'''
text=f'''# ShorelineForm01 — AAA51 shoreline progress

The beach has a gentler sand-to-water profile. The raised lip is reduced, the dependent
optical depth texture follows the revised bank, and693 affected stones remain embedded.
This is modest local progress toward the reference images; NI-AAA remains unfinished.

[Authoring record](../../../../artifacts/islands/island_02/shoreline-form-v001/AUTHORING.md)
owns the guarded workflow, source hashes, limitations and recovery history.

## Delivered scope

One terrain mesh and one dependent water material changed, with693 vertical stone shifts.
1136 source vertices /2533 faces regraded; every XY coordinate, triangle topology, UV and
contact color stays exact.6054 other source objects preserved; current tree derivatives,
grass, accepted cliffs/materials, sky, home, jetty and combat remain. Full593-actor scope
checked, with only<=6.67e-16 transform decomposition roundoff on changed stones.

All2,985,174 imported triangles match source exactly, normals within0.3891degrees of
packing precision.45 paired protected collision checks match;82 changed bank rays match
source within0.000937cm. No changed C++ or Blueprints.239 protected /31 unrelated file
hashes exact. Save24884 / fresh23816 verified; all owners/listeners released.

Map SHA`{s['map_sha256']}`. BuiltData unchanged.
Saved/reopened source`DriftwoodCove_ShorelineForm01.blend`, SHA`{s['source_sha256']}`.
Four active new native assets and five unassigned FBX placeholder materials retained.
The first map save succeeded; an overly narrow asset-count receipt was corrected after
explicit inspection, without repeating the save. Source proposal rejected one thin face
before authoring and pinned it in the final revision. No guard was weakened.

## Visual and delivery evidence

Close/profile/float before-after pairs, beach/aerial and fresh views inspected.
42 moving-camera frames retained;003/021/040 actually viewed. Water animates live between
stills; no matched-time claim. The fresh image was early in texture streaming; full-detail
packaged captures own final appearance. Only listed sampled frames are visually reviewed.

Both launchers select **D:/SeaplaneVR-Builds/new-island-shoreline-form-1/archive/Windows**.
Full source/cook/archive and relevant dependencies reverified; package SHA`{p['package_sha256']}`.
Normal initial player/aircraft/gangway/rival contract verified. Three packaged1600x900
mono600-frame views: {timing}. These timings do not establish speedup, VR90Hz, flight,
taxi, firing or headset acceptance. No new native ABAB timing: same triangles/draw groups
and water shader operations. Prior archives preserved.

The retained raw archive has{len(e['entries'])} entries and{len(e['viewed_images'])} actually
viewed images; every ZIP entry SHA verified. See evidence-manifest.json and raw-evidence.zip.

## Next

{next_action}
'''
(A/'README.md').write_text(text)
state=R/'docs/goals/GAME-STATE.md';t=state.read_text();a=t.index('**Current AAA51 /');b=t.index('**Previous AAA49',a)
prior=t[t.index('**Delivered AAA50',a):t.index('**Next:**',a)]
delivered=f'''**Delivered AAA51 / ShorelineForm01 saved, reopened and packaged.**
Retained local shoreline PROGRESS; NI-AAA ACTIVE, unfinished.
[Review/evidence](../audits/new-island/2026-09-20-shoreline-form/README.md).
Gentler beach bank:1136 vertices /2533 faces, -.168463/+ .467934m;693 stones reanchored.
Source SHA{s['source_sha256']}; full source saved/reopened/exported.
Only terrain mesh, dependent water material and measured stone Z shifts differ across
593 actors. All other fields exact except<=6.67e-16 changed-instance decomposition noise.
239 protected /31 external hashes exact. Accepted cliffs, trees/wind, grass, sky, jetty,
home, combat and central route/turning faces preserved. Source1/native1 of3 trials.
Vertex height thresholds are not exact surface boundaries; read shoreline-form-v001/AUTHORING.
2,985,174 imported triangles exact; UVs/colors preserved.45 paired protected collision
controls exact;82 changed bank rays within0.000937cm of source. No new C++/BP work.
Close/profile/float pairs, beach/aerial/fresh plus3 motion samples viewed.42frames retained.
Save24884/fresh23816 verified and closed. Map{s['map_sha256']}.
BuiltData148e438f... unchanged. Both launchers select
**D:/SeaplaneVR-Builds/new-island-shoreline-form-1/archive/Windows**.
Package SHA{p['package_sha256']}; full source/cook/archive and startup verified.
Packaged600-frame mono timings: {timing}.
No speedup, full AAA, played arrival/firing or headset acceptance. All owners released.
{len(e['entries'])}raw records /{len(e['viewed_images'])}viewed images retained.
Scoped proof: gates/mcp/aaa51-shoreline-form-checkpoint/checkpoint-head-verified.json.

'''
t=t[:a]+delivered+prior+'**Next:** '+next_action+'\n\n'+t[b:]
t=t.replace('AAA50 rounded beach sediment delivered; NI-AAA active.','AAA51 gentler shoreline delivered; NI-AAA active.').replace('Its original aerial-combat-1 archive remains intact. The current AAA50 archive below','Its original aerial-combat-1 archive remains intact. The current AAA51 archive below')
state.write_text(t)
prompt=f'''Continue NI-AAA from `CLAUDE.md`, `docs/goals/NEW-ISLAND-AAA-GOAL.md` and the single
NEW-ISLAND block in `GAME-STATE.md`. The user accepts the cliffs/island/jetty and wants
beautiful trees, beach and water around the compact cosy lagoon with navigable natural
rock arch. References are not to scale. Preserve home, normal flight/taxi and jetty use.

Latest AAA51: ShorelineForm01 source/native/package delivered; previous turn PROGRESS.
Verify gates/mcp/aaa51-shoreline-form-checkpoint/checkpoint-head-verified.json before work.
Read shoreline-form-v001/AUTHORING.md and2026-09-20-shoreline-form audit. Source1/native1.
Map{s['map_sha256']}; source{s['source_sha256']}.
Current buildD:/SeaplaneVR-Builds/new-island-shoreline-form-1/archive/Windows,
package SHA{p['package_sha256']}. All owners/listeners released. Inspect fresh processes
before launching; one GPU owner and serial MCP. Preserve31 unrelated pinned files, including
combat. Do not reset/stage them. Only official Blender/Unreal MCP for scene/asset mutations.
Store large files onD; new native namespaces must have a D-backed junction BEFORE import.

Authoritative full master is shoreline-form-v001/DriftwoodCove_ShorelineForm01.blend.
Historical trees/grass in that master are proxies; actual current18 tree derivatives and
BeachTufts02 remain separately authoritative. Never reimport old bulky tree geometry.
693 source/native stone heights now follow the revised sand bank; use current mapping.
Current terrainSM_Island02_ShorelineForm01 and waterMI_ShorelineForm01_Water live in
ShorelineForm_V1Trial; dry sand remains MineralBeach02; skyRegionalSky01.

{next_action}

Do not call the goal complete on this shoreline pass. No flight/taxi/firing/headset or
user final visual acceptance was performed. The45protected collision controls/82source
rays and three600-frame packaged mono views are scoped checks only. Keep evidence and
update the single state block, sources, saved assets and current package after retained work.
'''
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text(prompt)
print('Updated single NEW-ISLAND state, continuation prompt and audit')
