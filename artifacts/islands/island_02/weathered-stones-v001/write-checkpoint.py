from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-weathered-stones';runtime=R/'gates/journey-package/runtime-weathered-stones-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
saved=read(H/'saved-manifest.json');package=read(H/'package-reverified.json');preserved=read(A/'preservation.json');evidence=read(A/'evidence-manifest.json');metrics=read(runtime/'metrics.json');selection=read(H/'launcher-selection.json');owners=read(H/'owners-closed.json')
assert not owners['owners'] and not owners['listeners']
assert saved['result']=='WEATHERED_STONES_FRESH_EDITOR_VERIFIED' and package['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED' and read(runtime/'startup-contract.json')['result']=='PASS'
assert read(H/'package-images-viewed.json')['views']==['stone_close','reef_close','beach_to_water']
timings={v['view']['name']:v['statistics']['GPUTime']['median'] for v in metrics['views']}
block=f'''**Current AAA-36 / WeatheredStones01, from verified d058ca06.**
AAA-35 classified diagnostic PROGRESS; this pass retained art PROGRESS. NI-AAA ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-20-weathered-stones/README.md).
599 submerged stones retain exact placements, materials and NoCollision; only four
mesh bindings differ across all593actors. Four local smoothing passes and smooth normals
remove harsh layered edges, retaining572triangles per prototype. All1,162plants exact.
Source WeatheredStones01 saved/reopened by Blender17688, SHA{saved['source_sha256']}.
7,910other source objects exact;172,512stone vertices contact/submergence checked.
Native source positions/topology exact; maximum packed-normal error0.35412degrees.
Six matched close/shelf/beach images and3/21/40of43motion frames inspected; whole motion
sequence not certified. Uniform gravel, some dark stone contrast and arch band remain.

Author412 and fresh16276 verify/save/reopen/close. Map{saved['map_sha256']}.
BuiltData148e438f... exact; previous sources, tree derivatives and native assets retained.
Stage weathered-stones-v001; native WeatheredStones_V1Trial; read AUTHORING.md.
BuildCookRun253.97s succeeds. Complete source/cook/archive and startup checks pass;
both launchers select **D:/SeaplaneVR-Builds/new-island-weathered-stones-2/archive/Windows**.
PackageSHA{package['package_sha256']}. TwigContinuity archive retained.
Packaged600-frame mono GPU medians: stone_close{timings['stone_close']:.4f}ms,
reef_close{timings['reef_close']:.4f}ms, beach_to_water{timings['beach_to_water']:.4f}ms.
Three package images actually viewed. No controlled timing comparison, played or stereo
approval. Prior close foliage12.1262ms remains an open performance issue.
{preserved['protected_files']}protected hashes and seven unrelated edits exact; no live GPU owners/listeners.
Evidence{len(evidence['raw_entries'])}raw entries,12actually-viewed images. Source/failed launches/restoration
receipts retained. First package1 caught editor shutdown; its retry rejected the existing
failed run. Build2 is independent. Scoped commit verification follows in
gates/mcp/aaa36-weathered-stones-checkpoint/checkpoint-head-verified.json.

**Next:** improve uniform gravel/sediment transitions around the now-weathered stones.
Inspect current Pattern03 branches (shore-pattern-v001/config3.json) against reference
shallows; compare one bounded sediment treatment in close/shelf/beach views. Preserve
current WeatheredStones source/meshes, ShelfFairing terrain, TwigContinuity foliage,
accepted cliffs/jetty, original water and home. Do not repeat stone rounding or rejected
AAA-35 water controls. Fine foliage/LOD, arch reflection and integrated user review remain.

'''
state=R/'docs/goals/GAME-STATE.md';text=state.read_text();start=text.index('**Current AAA-36');end=text.index('**Previous AAA-35',start);state.write_text(text[:start]+block+text[end:])
prompt=R/'docs/goals/NEW-ISLAND-PROMPT.md';text=prompt.read_text();start=text.index('Latest completed investigation:');end=text.index('```text',start)
intro='''Current delivered checkpoint: **AAA-36 WeatheredStones01**, layered over TwigContinuity01,
ShelfFairing01, StoneDepth01 and FoliageNormals01. Read GAME-STATE and
`artifacts/islands/island_02/weathered-stones-v001/AUTHORING.md`. The four shared reef
meshes now have rounded edges and smooth shading; all599placements remain exact.
Saved/reopened source/native map13388cac... and new-island-weathered-stones-2 package
are verified. Both launchers select that archive; previous versions remain available.

Next: improve the uniform gravel/sediment transitions using current Pattern03 material
branches. Preserve accepted cliffs, all current tree replacements, WeatheredStones and
ShelfFairing shore geometry, water, jetty and home island. Do not redo completed stone
rounding or tree replacement. AAA-35 water controls were rejected and exactly restored;
its diagnostic fog/transmission evidence is not a production arch-reflection fix.
Goal ACTIVE. Current limitations, evidence, ownership and exact queue are in GAME-STATE.

'''
prompt.write_text(text[:start]+intro+text[end:])
audit=A/'README.md';text=audit.read_text();table='\n'.join(f"| {v['view']['name']} | {v['statistics']['GPUTime']['median']:.4f} | {v['statistics']['GPUTime']['p95']:.4f} |" for v in metrics['views'])
delivery=f'''Current playable build: `D:/SeaplaneVR-Builds/new-island-weathered-stones-2/archive/Windows`,
selected in both existing launchers after complete source/cook/archive and normal startup
verification. The prior TwigContinuity archive is retained. BuildCookRun253.97s, exit0.
PackageSHA`{package['package_sha256']}`.

All three packaged images were inspected. Each stationary camera has600verified native
CSV frames at1600x900 D3D11/SM5, RTX3070, mono. These are observations, not a controlled
performance comparison or90Hz/PSVR2 acceptance.

| View | Median GPU ms | P95 GPU ms |
|---|---:|---:|
{table}

![Current packaged shore](packaged-stone_close.png)

{preserved['protected_files']}protected file hashes, prior master/tree derivatives and seven unrelated edits match.
No live authoring/game owners or8000/9876listeners remain. Evidence manifest binds
{len(evidence['raw_entries'])}raw files and12actually-viewed images. See source AUTHORING.md for reproduction.
'''
text=text.replace("Package review and final launcher selection are pending this audit's completion.",delivery);audit.write_text(text)
print('GAME-STATE, resume prompt and audit updated from completed receipts')
