"""Persist the delivered stage and exact next work after verification and selection."""
from pathlib import Path
import json,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-lagoon-readability';runtime=R/'gates/journey-package/runtime-lagoon-readability-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');p=read(H/'package-reverified.json');e=read(A/'evidence-manifest.json');m=read(runtime/'metrics.json')
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED'
assert read(H/'preservation.json')['result']=='LAGOON_READABILITY_PRESERVATION_PASS'
assert read(H/'ownership-released.json')['result']=='ALL_ART_OWNERS_RELEASED'
timing='; '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+' ms' for x in m['views'])
text=f'''# ColumnExtinction02 — AAA44 retained water progress

The conspicuous angular blue boundary across the foreground on approach to the arch
is removed. The final destination opacity override now uses the actual water-column
depth from the existing seabed atlas. Previously it inferred depth from screen space,
which exposed the projected outline of distant underwater terrain at low viewpoints.
The native A/B intervention supports that cause for this specific boundary; it does
not establish a cause for every interior reflection or dark patch.

One Custom22 code change and one input from the existing bathymetry texture. No new
texture sample. ColumnExtinction02 duplicates the actual animated production parent;
all other observed nodes/outputs/settings, seven Time connections, scalar/vector/texture
parameters, instance overrides and advanced reflection flags match. Outside the
destination atlas the new mask is zero, preserving the original home opacity formula.
Depth19, shoreline foam, refraction, wave detail, Reflection10 cube and physical water
are unchanged. Source graph2be9b397...; live graph{s['signature']}.
Read prepare-live.py and live-prepared.json for the exact native graph proof.

Only GEN_Sea's one material assignment changes. All other observed fields across593
actors are exact, including Guns.210protected source/native files and31external edits
remain exact. Preserved:1,162plants/current wind,283beach/4,606upper grass,1,855dry and
599submerged stones, beach grounding, approved cliffs AND materials, jetty/home,
navigation, physics, controls and combat. No C++ or Blueprint changes in this art stage.

## Source, save and reopen

Full master remains shore-contact-v002/DriftwoodCove_BeachStones01.blend,
SHA256{s['source_sha256']};18TwigContinuity tree derivatives remain authoritative.
Supplementary beach source remains beach-tufts-v002/BeachTufts02.blend,
SHA256{s['grass_source_sha256']}. Do not overwrite those derivatives with old prototypes.
Native namespace /Game/SeaplaneVR/Islands/Island02/LagoonReadability_V1Trial.
Only M_ColumnExtinction02 and MI_ColumnExtinction02 are assigned for production.
Frozen01 is retained solely as a fixed42-second comparison, never a production water.
Unreal MCP1796 saved; fresh24484 verified all593actors, saved packages, current graph,
parameters/settings and actual entrance pixels. Map SHA256{s['map_sha256']}.
BuiltData SHA256{s['built_data_sha256']}, exact. Rollback map retained here.

## Actual evidence and limits

Started with five fresh packaged aerial/overhead/entrance/beach/canopy views from the
AAA43 build and actually inspected original reference4 and compact references1/5.
Native view confirmed the boundary was not limited to packaged diagnostic cameras.
Five fixed42-second pairs inspected: entrance boundary removed; overhead, beach, shelf
and home water visually consistent. Other home-image material/foliage content differed
transiently; no whole-image pixel equality claim. The animated live view and fresh-editor
view confirm persistence.41native moving-camera frames retained; only003/022/039
actually viewed. The sampled approach/arch/inner views retain the legitimate reflections.

Native entrance ABAB600frames per phase: GPU19.1478/19.2716/19.28255/19.32335ms;
translucency.2027/.2018/.2039/.2018ms;917draws each. Small total drift occurs across
both baseline/candidate phases; no attributable water-cost increase or speedup claim.
All callback settings, preview and camera restored successfully. These desktop editor
numbers do not satisfy the project's90Hz stereo target.

Four current packaged1600x900 mono views actually inspected,600frames each:
{timing}. Complete source/cook/archive verification passes after runtime review.
The initial player/independent-aircraft/gangway contract and24-part airborne rival
startup pass. This stage does not claim played boarding, flight, taxi, firing or VR.
Both launchers select D:/SeaplaneVR-Builds/new-island-lagoon-readability-1/archive/Windows.
The previous BeachTufts02 and aerial-combat archives remain intact.
Package receipt SHA256{p['package_sha256']}.
All editor/build/runtime owners and MCP listeners released. Only the two generated
FileOpenOrder logs restored to their immediate prebuild bytes; combat files untouched.
{len(e['entries'])}raw entries and{len(e['viewed_images'])}actually viewed images retained.

## Exclusions and remaining work

First frozen-entrance-1 screenshot lacked correctly rendered water/some sky and is
excluded. A subsequent identical frozen material rendered correctly without modification;
the transient's cause is not proven. First motion launch failed before editor access
because standard Python lacks mcp. Use .runtime_logs/blender-mcp-venv/Scripts/python.exe.
The successful motion client reported HTTP202 on session closure after restored completion.
The first cooked-dependency check expected the now-unassigned ShelfFairing01 water parent.
The verifier was corrected to require the actual saved ColumnExtinction02 parent and its
textures; corrected check passed on the unchanged package. See cook-check-recovery.json.
AAA35 broad depth/fog reroutes and AAA42 radiance variants stay rejected/unassigned;
this correction changes only the final opaque override, not those broader paths.

NI-AAA remains ACTIVE and unfinished. Next compare the current interior lagoon from
waterline and above against compact reference1/6: isolate remaining flat/dark water
regions from legitimate reflection/shadow before editing. Keep the accepted entrance
correction, cliffs, current trees/wind, beach contact and route intact. Then judge canopy,
beach and water together; do not automatically return to another grass micro-adjustment.
Fine foliage/grass aliasing, close foliage cost, coherent reference likeness in normal
play, user visual review and final stereo performance remain open.
Scoped commit proof: gates/mcp/aaa44-lagoon-readability-checkpoint/checkpoint-head-verified.json.
'''
assert not (H/'INVESTIGATION.md').exists();shutil.copy2(H/'AUTHORING.md',H/'INVESTIGATION.md');(H/'AUTHORING.md').write_text(text)
(A/'README.md').write_text(text+'\n![Entrance before](aaa44-frozen-entrance-2-entrance_taxi.png)\n\n![Entrance after](aaa44-extinction-entrance-1-entrance_taxi.png)\n\n![Current playable lagoon](runtime-lagoon-readability-review-1-lagoon_overhead.png)\n')
for n in ('preservation.json','saved-manifest.json','package-reverified.json','launcher-selection.json','fresh-render-proof.json','ownership-released.json','visual-review.json'):shutil.copy2(H/n,A/n)
for n in ('metrics.json','startup-contract.json','combat-startup.json','visual-review.json'):shutil.copy2(runtime/n,A/('packaged-'+n))
block=f'''**Current AAA44 / ColumnExtinction02 delivered, over AAA43 art and existing combat.**
Retained water PROGRESS; NI-AAA ACTIVE, unfinished. [Review/evidence](../audits/new-island/2026-09-20-lagoon-readability/README.md).
Entrance foreground angular opacity boundary removed. Custom22 uses destination
bathymetry column depth; all other graph fields/settings/parameters and7Time edges exact.
One GEN_Sea material assignment; all other593actor fields exact including Guns.
210protected/31external files exact. Trees/wind,283beach/4606upper grass,1855dry/599
submerged stones, accepted cliffs AND materials, jetty/home and navigation preserved.
Source master/18tree derivatives/BeachTufts02 unchanged. Read lagoon-readability-v001/
AUTHORING.md and saved-manifest.json. Save1796/fresh24484 verify map
{s['map_sha256']}; BuiltData148e438f... exact.
Five fixed-time water pairs, live/fresh entrance viewed;41motion frames retained,
only003/022/039viewed. ABAB600frame GPU19.1478/19.2716/19.28255/19.32335ms,
water~.202ms and917draws; no attributable water-cost increase or headset acceptance.
Four packaged600frame mono views: {timing}.
Both launchers select **D:/SeaplaneVR-Builds/new-island-lagoon-readability-1/archive/Windows**.
Package SHA256{p['package_sha256']}. Full source/cook/archive and initial player/
gangway/24-part rival startup verified. Previous43/combat archives intact. No played/VR claim.
All owners/listeners released. {len(e['entries'])}raw entries/{len(e['viewed_images'])}viewed images retained.
First frozen capture transient excluded; diagnostic frozen01 never assigned for production.
Scoped commit proof: gates/mcp/aaa44-lagoon-readability-checkpoint/checkpoint-head-verified.json.

**Next:** inspect current interior waterline/overhead against compact references1/6;
distinguish remaining flat/dark water areas from legitimate reflections/shadows before
a different correction. Preserve this entrance fix, approved cliffs, complete trees/wind,
beach contact, combat/navigation. Then review canopy/beach/water cohesion. Do not repeat
AAA35 broad reroutes, AAA42 rejected controls or default to another grass micro-adjustment.
Fine foliage aliasing, close foliage cost, normal-play/user review and final VR remain.

'''
q=R/'docs/goals/GAME-STATE.md';t=q.read_text();a=t.index('**Current AAA44 /');b=t.index('**Delivered AAA43 /',a);t=t[:a]+block+t[b:];t=t.replace('work resumed after combat release; AAA43 delivered.','work resumed after combat release; AAA44 delivered.').replace('The current AAA43 archive below','The current AAA44 archive below');q.write_text(t)
q=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=q.read_text();a=t.index('Current delivered checkpoint:');b=t.index('```text',a);t=t[:a]+'''Current delivered checkpoint: **AAA44 ColumnExtinction02**, over AAA43 BeachTufts02
and existing aerial combat. Read GAME-STATE and lagoon-readability-v001/AUTHORING.md.
The entrance foreground opacity boundary is removed using real destination column
depth. Only one sea material binding changes; normal animation/home formula retained.
All593other actor fields,210protected/31external files exact. Source master,18tree
derivatives andBeachTufts02 unchanged. Saved/reopened/packaged and both launchers select
new-island-lagoon-readability-1. All owners closed. NI-AAA ACTIVE, unfinished.

Next inspect remaining interior waterline/overhead flat/dark areas against compact
references1/6, separating actual shader defects from legitimate shadows/reflections.
Retain approved cliffs/materials, current trees/wind, beach contact, combat/navigation.
Do not repeat AAA35/AAA42 rejected controls. Fine foliage aliasing, close foliage cost,
normal-play/user visual review and final stereo performance remain open.

'''+t[b:];q.write_text(t)
print('Durable AAA44 checkpoint written; goal remains active')
