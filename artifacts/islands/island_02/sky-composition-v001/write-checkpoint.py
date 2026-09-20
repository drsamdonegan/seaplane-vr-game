"""Write durable state after verified delivery; do not imply final NI-AAA acceptance."""
from pathlib import Path
import json,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-sky-composition';run=R/'gates/journey-package/runtime-sky-composition-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');p=read(H/'package-reverified.json');e=read(A/'evidence-manifest.json');m=read(run/'metrics.json')
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED';assert read(H/'preservation.json')['result']=='SKY_COMPOSITION_PRESERVATION_PASS';assert read(H/'ownership-released.json')['result']=='ALL_ART_OWNERS_RELEASED'
timing='; '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+' ms' for x in m['views'])
next_action='''Compare the saved sky, water reflections and shoreline together at beach and float
height against compact references1/6. Inspect the actual water graph, normal and
reflection inputs before any new preview; diagnose the remaining uniform turquoise
surface and broad submerged slab shapes. Keep water level, transparency safety and home
appearance intact. Do not restart rejected rock scattering or global brightness tuning.
The ReefBed02 study remains parked at source2/3/native3/3. Fine foliage aliasing, close
canopy cost and reference-like seabed structure remain unresolved. Preserve accepted
cliffs/materials, current trees/wind, beach/jetty/camp, combat and navigable arch.'''
text=f'''# RegionalSky01 — AAA48 retained sky progress

Fuller white cumulus and richer blue improve the lagoon and beach composition.
The full NI-AAA goal remains ACTIVE. This is a working improvement, not user approval
or final AAA quality. Exact user references remain the art target and are not to scale.

## Source and exact scope

The old visible sky used the unlit8K Kloppenheim05 panorama. Its large pale area explains
the featureless upper sky; current parameters were brightness1.55 and tint(.93,.99,1.16).
Two unmodified CC0 Poly Haven JPG panoramas inspected; Sunflowers selected for cumulus.
Source: https://polyhaven.com/a/sunflowers_puresky (Sergej Majboroda/Jarod Guest).
SHA256dd4a613cf855af44aa11eac1ec59b44061653988dcbe210e408232bb6352d729.
API/provenance/license receipts in sources/. No generated or retouched source images.

One SkyDome material binding changes to MI_RegionalSky01. Its parent retains all original
nodes/settings/parameters and adds a camera-direction panorama branch. The photographed
sun aligns to the unchanged native sun with azimuth and3.913degree elevation correction.
Full regional weight within1.1km of island02, smooth fade to zero at2.1km; low horizon
retains the old branch. Home remains outside the region. Exact recipe/graphs retained.
Three new assets: T_SunflowersSky01, M_RegionalSky01 and MI_RegionalSky01.
Static visible photographic sky; no new cloud lighting/reflection simulation is claimed.

All other observed fields across593actors exact.220protected/31external files exact.
No geometry/collision, light/exposure, water, tree, beach, gameplay or Blueprint edits.
1,162plants,283beach/4,606upper grass,1,855dry/599submerged stones remain.
Full BeachStones01 source SHA{s['source_sha256']};18TwigContinuity derivatives unchanged.
BeachTufts02 SHA{s['grass_source_sha256']} unchanged.

## Review and verification

First native visual cycle retained. Original/candidate beach, bowl and home-sky pairs
viewed, plus candidate whole-island. A7,600pixel unobscured home-sky rectangle differs
by at most1/255 per channel (mean0.16658), consistent with the preserved home branch;
this is not a whole-image or bitwise render-equality claim.84approach-camera frames retained;000/028/056/083
actually viewed. Samples show gradual cloud blending, no hard region edge. Camera-only
movement, no aircraft flight or stereo acceptance. Client202 teardown followed restored
successful operation. Native ABAB600frames GPU13.8925/14.2463/14.0154/13.96525ms;
basepass5.69245/5.7282/5.7364/5.7426;1037draws each. Small variable total cost; no
material measured regression or speedup claim. This does not meet/prove90Hz stereo.

Save23504/fresh18968 verified world, original/candidate graph, texture, parameters and
asset hashes. Fresh bowl pixels inspected. Map SHA{s['map_sha256']}.
BuiltData{s['built_data_sha256']} unchanged.
Original map retained in JourneyBeforeSkyComposition.umap.rollback.
First preparation failed on async texture dimensions; exact partial import inspected
then resumed. Initial home-view key failed before capture/mutation. Save receipt inherited
old operation labels; diagnostic metadata corrected, original MCP receipt retained.

Four packaged1600x900views actually inspected,600native CSV frames each: {timing}.
Full source/cook/archive and sky dependencies verified, normal initial player/aircraft/
gangway and24-part rival startup pass. No boarding/flight/firing/headset claim in this pass.
Frame-time maxima remain in raw metrics; GPU medians alone are not a frame-pacing pass.
Both launchers select D:/SeaplaneVR-Builds/new-island-sky-composition-1/archive/Windows.
Package receipt SHA{p['package_sha256']}. PriorAAA45/combat archives preserved.
All owners/listeners released. {len(e['entries'])}raw records/{len(e['viewed_images'])}viewed native/runtime images
retained; source panoramas remain in sources/. Scoped commit proof in
gates/mcp/aaa48-sky-composition-checkpoint/checkpoint-head-verified.json.

## Next art priority

{next_action}
Normal-play/user visual review and final performance delivery remain.
'''
(H/'AUTHORING.md').write_text(text)
(A/'README.md').write_text(text+'\n![Original lagoon sky](aaa48-original-bowl-1-bowl_waterline.png)\n\n![Current packaged lagoon](runtime-sky-composition-review-1-bowl_waterline.png)\n')
for n in ('preservation.json','saved-manifest.json','package-reverified.json','launcher-selection.json','ownership-released.json','visual-review.json','home-sky-roi.json'):shutil.copy2(H/n,A/n)
for n in ('metrics.json','startup-contract.json','combat-startup.json','visual-review.json'):shutil.copy2(run/n,A/('packaged-'+n))
block=f'''**Current AAA48 / RegionalSky01 delivered over AAA45 and existing combat.**
Retained visual PROGRESS; NI-AAA ACTIVE, unfinished. [Review/evidence](../audits/new-island/2026-09-20-sky-composition/README.md).
Fuller photographic cumulus improves the lagoon/beach composition. Three new assets and
one SkyDome binding; all other593actor fields exact. Original sky branch remains at home
and low horizon; regional blend1.1–2.1km, photographed sun aligned to unchanged native sun.
220protected/31external exact. Accepted cliffs/materials, trees/beach/water, navigation and
combat preserved. Master/18tree derivatives/BeachTufts02 unchanged. No source geometry edits.
Save23504/fresh18968 verified/closed. Map{s['map_sha256']}; BuiltData148e438f... unchanged.
Read sky-composition-v001/AUTHORING.md. Three native pairs, whole-island/fresh bowl viewed;
84motion frames retained,000/028/056/083viewed. Native ABAB600frame GPU13.8925/14.2463/
14.0154/13.96525ms,1037draws each. No material measured regression; no stereo claim.
Four packaged600frame mono views: {timing}.
Both launchers select **D:/SeaplaneVR-Builds/new-island-sky-composition-1/archive/Windows**.
Package SHA{p['package_sha256']}. Complete source/cook/archive, sky dependencies and normal
player/aircraft/gangway/rival startup verified. PriorAAA45/combat archives preserved.
All owners/listeners released. {len(e['entries'])}raw records/{len(e['viewed_images'])}viewed images retained.
Scoped commit proof: gates/mcp/aaa48-sky-composition-checkpoint/checkpoint-head-verified.json.

**Next:** {next_action}
Normal-play/user visual review and final performance delivery remain.

'''
q=R/'docs/goals/GAME-STATE.md';t=q.read_text();a=t.index('**Current AAA48 /');b=t.index('**Rejected AAA47 /',a);t=t[:a]+block+t[b:];t=t.replace('AAA47 pilot rejected/restored; AAA45 delivered.','AAA48 sky delivered; AAA47 pilot remains rejected.').replace('The current AAA45 archive below','The current AAA48 archive below');q.write_text(t)
q=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=q.read_text();a=t.index('Current checkpoint:');b=t.index('```text',a);t=t[:a]+'''Current checkpoint: **AAA48 RegionalSky01 delivered**, overAAA45 and existing combat.
Read GAME-STATE and sky-composition-v001/AUTHORING.md. Fuller photographic cumulus,
regional1.1–2.1km blend, original sky at home; one SkyDome binding.220protected/31external
files and all other593actor fields exact. Saved/reopened/packaged; both launchers select
new-island-sky-composition-1. All owners released. NI-AAA ACTIVE; no final user/VR approval.

Next: '''+next_action+'\n\n'+t[b:];q.write_text(t)
print('Durable AAA48 delivery written; NI-AAA remains active')
