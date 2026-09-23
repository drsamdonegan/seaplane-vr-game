from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
assert read(H/'preservation.json')['selected_new_package'] is True
assert read(H/'native-evidence-manifest.json')['result']=='EVERY_ARCHIVE_MEMBER_VERIFIED'
assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
s=read(H/'production-manifest.json');package=read(Path(s['package']));assert len(package['package_files'])==51
block=f"""**AAA160 - WaterFacet01 delivered; current playable selected; NI-AAA ACTIVE.**
H160=artifacts/islands/island_02/water-facet-delivery-v001; parentcf100d31.
PROGRESS: exact H158/H159 qualified water saved/reopened/fresh/package delivered.
Read REVIEW.md. Only sea material0/override0 changed in complete625world; independent
world-difference.json verifies all other recorded fields exact. Map1a1251f9,
BuiltData148e438f,24selected packages; prior4de01fee rollback retained. H160 is now
canonical authored/packaged state. Native25692 saved/reopened; fresh25044 verified
graph5c702734/instance params/all11explicittexture fields/625world. Four settled
native sun captures have verified actual camera metadata; final2038x788opened.
Build new-island-water-facet-1: exit0,0errors/6warnings (XR,MCP,4slowcache). Full
source/cook/stage/archive audit and post-runtime recheck PASS;653required dependencies.
Package{s['package_sha256'][:8]},51payload files. Both launchers select
D:/SeaplaneVR-Builds/new-island-water-facet-1/archive/Windows; previousreflection-
filter-1 retained and all51previouspayload files exact.19unrelated/31external files,
26prior+newassets and map/BuiltData/rollback exact; only launcher package paths changed.
Runtime19856 exited0; four native1600x900 originals opened: sun_patch,float_water,
arch_passage,home_water. Fine sun glints and ripples retained, cliff caustics present,
home consistent.2400CSVrows actualposesverified;GPUmedians4.7422/9.72235/10.7244/
12.5726ms respectively. MonoD3D11SM5 diagnostics, NOT VR90/stereo acceptance. Initial
player/aircraft/ramp and24part airborne-rival startup PASS; no new combat-play claim.
80raw evidence files archived with every member rehashed. All native GPU owners and
MCP listener closed. C~250MB; continue heavy outputs D-backed, no arbitrary deletions.
NEXT short current-package moving sun-glint/low-water review using bounded chained
EXEC capture (H156 pattern); H158 sampled native motion and H159 ABBA stay valid,
no unchanged shader/cost sweep. Judge regularity/aliasing during lateral movement.
User visual approval,actual arrival/taxi/berth/escape and stereo performance remain
open. Preserve closed foam/bedrock/fairing/scatter caps; never restore H155 or H151
as current production. Do not restart physical setup. FullNI-AAA remains ACTIVE.

"""
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');start=text.index('**AAA160');end=text.index('**AAA159',start);p.write_bytes((text[:start]+block+text[end:]).replace('\r\n','\n').replace('\n','\r\n').encode())
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';p.write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n').replace('\n','\r\n').encode())
p=H/'REVIEW.md';text=p.read_text();start=text.index('Package build and runtime verification pending.');text=text[:start]+f"""## Delivered package

Build new-island-water-facet-1 completed in432.08s with native exit0,0errors and6warnings (XR/MCP notices and4slow-cache reads). Full source/cook/stage/archive checks passed, including653scene/material dependencies. The post-runtime complete recheck passed. Package SHA256{s['package_sha256']};51payload files. Both launchers select the new archive; prior reflection-filter-1 and all51payload hashes remain intact.

Runtime19856 exited0 after four1600x900 native original images, all opened: sun_patch,float_water,arch_passage,home_water. The sun glare has fine ripple breakup; lagoon water retains broad cliff reflections and submerged forms; lower-cliff caustics remain and the home scene is consistent. All2400CSVrows retained and actualcamera positions/forward vectors verified. GPU medians4.7422,9.72235,10.7244,12.5726ms respectively. Stationary monoD3D11SM5 diagnostics are not stereo90Hz or played-route acceptance. Initial player/aircraft/ramp and24part rival startup pass, without claiming a new combat playtest.

The19unrelated and31external files,26prior/newmaterial packages, map/BuiltData/rollback were checked. Only the two launcher package-path fields changed externally.80raw evidence files are archived and every member rehashed. Both editors and packaged runtime closed normally; noGPU owner orMCP listener remains.

## Next bounded step

Review current-package glints during a short lateral water-level move using the bounded chained EXEC pattern fromH156. H158 sampled native motion andH159paired-cost qualification remain valid; do not repeat unchanged sweeps. FullNI-AAA remains active: user final visual approval, played arrival/taxi/berth/escape and stereo performance remain open. Preserve all rejected foam/bedrock/fairing/scatter caps and start from H160canonical state.
""";p.write_text(text)
print('Delivered checkpoint updated; full goal remains active')
