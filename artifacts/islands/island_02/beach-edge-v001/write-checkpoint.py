"""Write durable AAA50 state only after verified current package delivery."""
from pathlib import Path
import json,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
A=R/'docs/audits/new-island/2026-09-20-beach-edge';run=R/'gates/journey-package/runtime-beach-edge-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');p=read(H/'package-reverified.json');e=read(A/'evidence-manifest.json');m=read(run/'metrics.json')
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED'
assert read(H/'preservation.json')['result']=='BEACH_EDGE_PRESERVATION_PASS'
assert read(H/'ownership-released.json')['result']=='ALL_ART_OWNERS_RELEASED'
timing='; '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+' ms' for x in m['views'])
next_action='''Inspect the hard sand/water intersection and broad smooth submerged bank at the
current beach, close shoreline and float-height cameras against compact references 1/6.
Read beach-edge-v001, shore-finish-v001 and shelf-transition-v001 AUTHORING first.
Inspect the actual shore opacity/foam/depth-atlas inputs and terrain profile to separate
surface shading from bank geometry before choosing one coherent shoreline correction.
Retain MineralBeach02 dry detail; do not spend another pass adjusting gravel brightness.
Preserve approved cliffs/materials, current tree prototypes/wind, water level, home and
all route/turning/depth/jetty envelopes. Reflection refresh/global radiance and disconnected
submerged-rock trials remain rejected; ReefBed02 stays parked at source 2/3, native 3/3.
Foliage aliasing/shadow cost, reference-like seabed, jetty finish and final integrated
user/played/stereo review remain open.'''
text=f'''# MineralBeach02 — AAA50 beach detail progress

Rounded pebble grains embedded in dry sand replace the coarse shell/crackle overlay.
This improves walking-height detail and preserves the broad beach crescent. The full
NI-AAA goal remains ACTIVE and unfinished. Reference images are not to scale.

## Source and scope

Four unmodified 2K [Clean Pebbles](https://polyhaven.com/a/clean_pebbles) texture maps,
[CC0](https://polyhaven.com/license), photography Charlotte Baglioni / processing Dario
Barresi. Public API receipts, byte/MD5 checks and SHA256 values are in sources/.
The physical scan is 200 x 200 cm. No source image retouching or generated imagery.

M_MineralBeach02 copies the original M_BedBounce01_0 graph. Only three original overlay
nodes and the final roughness input change; nine nodes add the scanned normal/roughness
and height-aware deposits. Multiscale warped masks expose individual pebble tops among
fine sand gaps. Albedo is normalized against the scan's mean, preserving local sand tone.
Normal strength 0.5; roughness constrained to 0.72–0.97. Original contact AO remains.
Graph, original settings, instance parameters and texture compression are verified.
The new dry mask starts at 40 cm. The previous noisy overlay could start near 37 cm;
old prepared receipts describe an intended below-40-cm preservation too broadly.
Unchanged wet-sand nodes and exact submerged sediment are the verified contract.

Two bindings only: terrain StaticMeshActor_380 / Island02_Continuous69_Diagnostic,
slots 1 and 3. Original terrain mesh, cliff slots and underwater material remain.
All other observed fields across 593 actors are exact. 231 protected / 31 external
file hashes exact, including unrelated combat. No geometry/collision, water/sky,
lighting, tree/wind, gameplay, C++ or Blueprint changes. 1,162 plants, 283 beach /
4,606 upper grass, 1,855 dry / 599 submerged stones remain. Master BeachStones01,
18 TwigContinuity derivatives and BeachTufts02 are exact; never reimport stale trees
from the master. 116 survey rays are first-contact diagnostics, not all terrain hits
and not gameplay passage validation.

Native BeachEdge_V1Trial holds eight saved assets: retained material/instance and four
textures, plus the rejected MineralBeach01 pair kept unassigned. Source trials 0;
native trials 2/3. MineralBeach01 broadened shell/coral fragments too much. Do not
reset the trial count or promote that rejected version.

## Review and verification

Original / retained close, detail, beach and float views inspected; rejected trial also
reviewed. 42 moving-camera frames retained, 003 / 021 / 040 actually inspected. Sparse
mono samples only, not whole-clip or played/headset acceptance. Client teardown 202
warning followed confirmed scene/camera restoration. No shader compilation errors.

Native ABAB 4 x 600 frames: GPU 13.74205 / 13.8271 / 13.7132 / 13.824 ms. Paired
cost +0.08505 / +0.1108 ms, with 927 draws each and unchanged primitive counts.
Shadow depths about 6.54 ms dominate. Small measured increase, not a speedup or
90 Hz stereo pass. Existing shadow cost and fine foliage edges remain unresolved.

Saved by editor 16756; reopened by fresh editor 12612. Full scene, graph, parameters,
texture properties and all eight package hashes verified. Fresh close view inspected;
both editors closed. Map SHA {s['map_sha256']}.
BuiltData SHA {s['built_data_sha256']} unchanged.
Rollback: JourneyBeforeBeachEdge.umap.rollback. Beach graph SHA {s['beach_signature']}.
Saved receipt's inherited bed-material mapping was corrected before reopen; physical
assets were unchanged. See original tool receipts as well as current saved-manifest.

Three packaged 1600 x 900 mono views inspected, each with 600 CSV frames: {timing}.
Current source/cook/archive and all required island, beach texture, sky, water and
combat dependencies verified. Normal player / aircraft / gangway and airborne rival
initialization pass. No boarding, flight, firing, taxi, user or stereo acceptance claim.
Frame-time tails are retained in metrics; GPU medians alone do not prove frame pacing.
Both launchers select D:/SeaplaneVR-Builds/new-island-beach-edge-1/archive/Windows.
Package receipt SHA {p['package_sha256']}. Prior AAA48/combat archives preserved.
All owners/listeners released. {len(e['entries'])} raw records and {len(e['viewed_images'])}
actually viewed images retained, with per-entry archive SHA256 verification.
Scoped commit proof: gates/mcp/aaa50-beach-edge-checkpoint/checkpoint-head-verified.json.

## Remaining work and next action

{next_action}
'''
(H/'AUTHORING.md').write_text(text)
(A/'README.md').write_text(text+'\n![Previous close beach](aaa50-original-close-1-shore_close.png)\n\n![Current packaged beach](runtime-beach-edge-review-1-shore_close.png)\n\n![Current packaged lagoon beach](runtime-beach-edge-review-1-beach_to_water.png)\n')
for n in ('preservation.json','saved-manifest.json','package-reverified.json','launcher-selection.json','ownership-released.json','visual-review.json','island-cook-verification.json'):shutil.copy2(H/n,A/n)
for n in ('metrics.json','startup-contract.json','combat-startup.json','visual-review.json'):shutil.copy2(run/n,A/('packaged-'+n))
block=f'''**Current AAA50 / MineralBeach02 delivered over AAA48 and existing combat.**
Retained close-beach PROGRESS; NI-AAA ACTIVE, unfinished.
[Review/evidence](../audits/new-island/2026-09-20-beach-edge/README.md).
Rounded scanned grains embedded in dry sand replace coarse shell/crackle fragments.
Two terrain sand bindings only; all other 593 actor fields exact. Eight assets saved,
including rejected MineralBeach01 unassigned; source 0 / native 2 of 3 trials used.
231 protected / 31 external hashes exact. Accepted cliffs/materials, trees/wind,
wet-sand nodes, submerged sediment, water/sky, geometry and navigation preserved.
Master / 18 tree derivatives / BeachTufts02 exact. Read beach-edge-v001/AUTHORING.md.
Save 16756 / fresh 12612 verified and closed. Map {s['map_sha256']}.
BuiltData 148e438f... unchanged. Native close/detail/beach/float pairs plus fresh close
viewed. 42 motion frames retained; 003/021/040 inspected. ABAB 600-frame GPU
13.74205/13.8271/13.7132/13.824 ms, 927 draws: +0.08505/+0.1108 ms paired increase.
Three packaged 600-frame mono views: {timing}.
Both launchers select **D:/SeaplaneVR-Builds/new-island-beach-edge-1/archive/Windows**.
Package SHA {p['package_sha256']}. Full source/cook/archive, beach/sky/water
dependencies and normal player/aircraft/gangway/rival startup verified. Prior archives
preserved. No final AAA, played arrival, firing or headset-performance acceptance.
All owners/listeners released. {len(e['entries'])} raw records / {len(e['viewed_images'])} viewed images retained.
Scoped commit proof: gates/mcp/aaa50-beach-edge-checkpoint/checkpoint-head-verified.json.

**Next:** {next_action}

'''
q=R/'docs/goals/GAME-STATE.md';t=q.read_text();a=t.index('**Current AAA50 /');b=t.index('**Current AAA49 /',a)
t=t[:a]+block+t[b:];t=t.replace('**Current AAA49 / reflection refresh rejected; AAA48 remains delivered.**','**Previous AAA49 / reflection refresh rejected; AAA48 was retained.**',1)
# The old next action is historical; the single live queue is directly above.
a=t.index('**Previous AAA49 /');b=t.index('**Delivered AAA48 /',a)
old=t[a:b];i=old.index('**Next:**');old=old[:i];t=t[:a]+old+t[b:]
t=t.replace('AAA49 reflection study rejected; AAA48 sky delivered.','AAA50 rounded beach sediment delivered; NI-AAA active.',1)
t=t.replace('The current AAA48 archive below','The current AAA50 archive below',1)
t=t.replace('**Next:** Compare the saved sky,','**Historical next after AAA48 (superseded above):** Compare the saved sky,',1)
q.write_text(t)
q=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=q.read_text();a=t.index('Current checkpoint:');b=t.index('```text',a)
t=t[:a]+'''Current checkpoint: **AAA50 MineralBeach02 delivered**, over AAA48 and existing combat.
Read GAME-STATE and beach-edge-v001/AUTHORING.md. Two terrain sand bindings introduce
rounded grains among fine-sand gaps. 231 protected / 31 external hashes exact, all other
593 actor fields exact. Saved/reopened/packaged; both launchers select new-island-beach-edge-1.
All owners released. Native 2/3 trials used, source 0; MineralBeach01 rejected/unassigned.
NI-AAA remains ACTIVE; shoreline integration and final user/played/stereo review remain.

Next: '''+next_action+'\n\n'+t[b:];q.write_text(t)
print('AAA50 delivery and precise continuation persisted; full NI-AAA remains ACTIVE')
