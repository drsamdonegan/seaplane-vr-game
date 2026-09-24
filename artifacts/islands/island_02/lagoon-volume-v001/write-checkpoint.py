"""Write the delivered state only after package, scope, evidence and owner verification."""
from pathlib import Path
import json,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-lagoon-volume';run=R/'gates/journey-package/runtime-lagoon-volume-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');p=read(H/'package-reverified.json');e=read(A/'evidence-manifest.json');m=read(run/'metrics.json');perf=read(Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa45-bounce-perf-1/metrics.json'))
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED';assert read(H/'preservation.json')['result']=='LAGOON_VOLUME_PRESERVATION_PASS';assert read(H/'ownership-released.json')['result']=='ALL_ART_OWNERS_RELEASED'
timing='; '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+' ms' for x in m['views'])
text=f'''# BedBounce01 — AAA45 retained lagoon progress

Shaded sand beneath the lagoon is modestly easier to see. This localized underwater
ambient fill preserves the direct cliff/canopy shadows and the original dry beach.
It is a retained working improvement, not final AAA quality or user acceptance.

## Diagnosis and exact change

Compact references1/6 and the current AAA44 packaged overhead were actually inspected.
Native GEN_Sea-hidden overhead and oblique controls show broad dark shapes remain on
the lit seabed. They follow direct cliff/canopy shadows; surface reflection alone is
not their main source. Water was restored before material work.

Two copies of the current BeachContactAO ground parents each gain one custom emissive
node. It reuses existing textured base colour and world position; no new texture sample.
The ambient contribution is base colour*0.7, smoothly faded from zero at30cm below sea
level to full at1.8m, localized to the lagoon. Emission is exactly zero at Z>=-30cm.
Original graph nodes/settings/outputs except emission and resolved parameters are exact;
proof in bounce-prepared.json and bed-bounce.py. Both compiled without errors and saved.
No water shader change: ColumnExtinction02, Reflection10, physical level/depth and wave
animation all remain. Cliff material slot0 and ridge slot2 remain exact.

Only three slots1/3/4 on Island02_Continuous69_Diagnostic change material bindings.
Every other observed field across593actors is exact, including Guns.212protected and
31external files match. Current1,162plants/wind,283beach/4,606upper grass,1,855dry/
599submerged stones, approved cliffs AND materials, jetty/home, controls and navigation
remain. No geometry, collision, C++ or Blueprint edits in this stage.

## Source and persistence

Full master remains shore-contact-v002/DriftwoodCove_BeachStones01.blend,
SHA256{s['source_sha256']}, with all18TwigContinuity derivatives retained.
Supplementary grass remains beach-tufts-v002/BeachTufts02.blend,
SHA256{s['grass_source_sha256']}. Do not overwrite current derivatives with old trees.
Four new native assets: M_/MI_BedBounce01_0 and M_/MI_BedBounce01_1 in
/Game/SeaplaneVR/Islands/Island02/LagoonVolume_V1Trial. Three bindings only.
Unreal MCP save15660/fresh5752 verified graph/parameters/packages/world and shelf pixels.
Map SHA256{s['map_sha256']}; BuiltData{s['built_data_sha256']} unchanged.
Prior map is JourneyBeforeLagoonVolume.umap.rollback; AAA44 archive remains intact.

## Evidence and limits

Four native original/candidate pairs inspected: overhead, oblique, bowl and shelf.
Improvement is modest, clearest in shadowed shallows. Deep flat regions and the shadow
outline remain. Existing submerged stones are still darker than sand; no obvious
isolated glow in the reviewed shelf image. Animated water differs between captures;
there is no fixed-time or whole-image equality claim.
42native motion frames retained, only003/021/040actually inspected. Sampled lagoon-to-
jetty/beach views have no obvious new abrupt transition. Not a played arrival or VR test.
The capture client reports HTTP202 on session closure after restored successful finish.

ABAB600frames each at the interior oblique camera: GPU13.4845/13.12905/13.07335/
13.03585ms; basepass3.87125/3.8339/3.8749/3.8564ms;743draws each. No measurable
increase and no speedup claim; total drift occurs in baseline and candidate phases.
The first baseline includes a508ms game-thread stall, retained in raw metrics; its
cause is unproven. All preview/settings/camera restored. Desktop mono is not90Hz stereo.

Four1600x900packaged views inspected,600frames each: {timing}.
The shelf frame-time distribution includes a99.1ms maximum spike; its6.8352ms GPU
median does not establish good frame pacing. Raw timing retained, cause unproven.
Complete source/cook/archive checks pass. Initial player/independent aircraft/gangway
state and24-part airborne rival initialize correctly. No boarding/flight/firing/VR
claim from this art pass; earlier combat tests belong to the separate combat work.
Both launchers select D:/SeaplaneVR-Builds/new-island-lagoon-volume-1/archive/Windows.
Package receipt SHA256{p['package_sha256']}. Prior44/combat archives preserved.
All owners/listeners released; only generated FileOpenOrder logs restored to their
immediate prebuild bytes. {len(e['entries'])}raw entries and{len(e['viewed_images'])}actually
viewed images retained in this audit. Source and unrelated work preserved exactly.
An older451.7MB water-optics audit was moved from C: to D: with all6hashes and
original paths preserved, leaving478MB free on C:. Prior CSV/Autosaves relocations
preserved all1384/234files but did not free C: because Saved was already D redirected.
See the three storage-relocation receipts; no files were discarded.

## Next art priority

NI-AAA remains ACTIVE and unfinished. Inspect the broad underwater floor against the
references: it still lacks the irregular limestone/sand structure that makes clear
water interesting. Prefer a source-led seabed variation pass with clustered fragments
and sand channels, confined outside the measured taxi/turning/depth envelope, over
another global brightness adjustment. First inspect actual source geometry/materials
and the current route masks. Preserve all accepted cliffs, current art and navigation.
Review the complete canopy/beach/water composition before more fine grass adjustments.
Fine foliage aliasing, close foliage cost, normal-play/user review and final VR remain.
Scoped checkpoint proof: gates/mcp/aaa45-lagoon-volume-checkpoint/checkpoint-head-verified.json.
'''
assert not (H/'INVESTIGATION.md').exists();shutil.copy2(H/'AUTHORING.md',H/'INVESTIGATION.md');(H/'AUTHORING.md').write_text(text)
(A/'README.md').write_text(text+'\n![Shaded shallows before](aaa45-original-shelf-1-shelf_detail.png)\n\n![Shaded shallows after](aaa45-bounce-shelf-1-shelf_detail.png)\n\n![Current packaged lagoon](runtime-lagoon-volume-review-1-interior_oblique.png)\n')
for n in ('preservation.json','saved-manifest.json','package-reverified.json','launcher-selection.json','fresh-render-proof.json','ownership-released.json','visual-review.json'):shutil.copy2(H/n,A/n)
for n in ('metrics.json','startup-contract.json','combat-startup.json','visual-review.json'):shutil.copy2(run/n,A/('packaged-'+n))
block=f'''**Current AAA45 / BedBounce01 delivered, over AAA44 and existing combat.**
Retained lagoon PROGRESS; NI-AAA ACTIVE, unfinished. [Review/evidence](../audits/new-island/2026-09-20-lagoon-volume/README.md).
Shaded sand more readable through water. Sea-hidden controls show broad dark shapes
follow actual lit seabed/direct shadows. Two duplicate ground parents gain textured
underwater ambient fill;3slots1/3/4 only. All original graph nodes/settings/parameters
exact. Dry emission zero. Water/cliff materials unchanged; full593actor scope exact.
212protected/31external exact, current trees/wind/grass/stones and all navigation retained.
Save15660/fresh5752 verified and closed. Map{s['map_sha256']}; BuiltData148e438f... unchanged.
Master/18tree derivatives/BeachTufts02 unchanged; read lagoon-volume-v001/AUTHORING.md.
Four native pairs inspected;42motion frames retained,003/021/040viewed. ABAB600frames
GPU13.4845/13.12905/13.07335/13.03585ms,743draws; no measured increase/speedup claim.
Four packaged600frame mono views: {timing}.
Both launchers select **D:/SeaplaneVR-Builds/new-island-lagoon-volume-1/archive/Windows**.
Package SHA256{p['package_sha256']}. Complete source/cook/archive and initial player/
gangway/24-part rival startup verified. Prior44/combat archives intact. No played/VR claim.
All owners/listeners released. {len(e['entries'])}raw entries/{len(e['viewed_images'])}viewed images retained.
Scoped commit proof: gates/mcp/aaa45-lagoon-volume-checkpoint/checkpoint-head-verified.json.

**Next:** compare broad underwater floor structure with the references. Inspect current
Blender floor/materials and route/depth masks before a source-led limestone/sand variation
pass outside taxi/turning envelopes. Do not repeat global brightness controls; direct
cliff shadows are legitimate. Then judge canopy/beach/water together. Preserve approved
cliffs/materials, current trees/wind, beach contact, entrance fix, combat and navigation.
Fine foliage aliasing, close foliage cost, normal-play/user review and final VR remain.

'''
q=R/'docs/goals/GAME-STATE.md';t=q.read_text();a=t.index('**Current AAA45 /');b=t.index('**Delivered AAA44 /',a);t=t[:a]+block+t[b:];t=t.replace('work resumed after combat release; AAA44 delivered.','work resumed after combat release; AAA45 delivered.').replace('The current AAA44 archive below','The current AAA45 archive below');q.write_text(t)
q=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=q.read_text();a=t.index('Current delivered checkpoint:');b=t.index('```text',a);t=t[:a]+'''Current delivered checkpoint: **AAA45 BedBounce01**, over AAA44 and existing combat.
Read GAME-STATE and lagoon-volume-v001/AUTHORING.md. Localized textured ambient fill
makes shaded submerged sand more readable; three ground material bindings only.
Water and approved cliff materials unchanged; all other593actor fields exact.
212protected/31external files exact. Source master/18tree derivatives/BeachTufts02
unchanged. Saved/reopened/packaged; both launchers select new-island-lagoon-volume-1.
All owners closed. NI-AAA ACTIVE and unfinished; no final played/VR/user acceptance.

Next inspect the actual Blender submerged floor/materials and route/depth masks.
Reference-like limestone clusters and sand channels outside taxi/turning envelopes
are the next art priority; avoid another global brightness tweak. Direct cliff shadows
are legitimate. Review canopy/beach/water cohesion while preserving approved cliffs,
current trees/wind, beach contact, combat and navigation. Fine aliasing/cost remain.

'''+t[b:];q.write_text(t)
print('Durable AAA45 delivered checkpoint written; full goal remains active')
