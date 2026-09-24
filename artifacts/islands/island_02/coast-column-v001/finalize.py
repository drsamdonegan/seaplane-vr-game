"""Retain AAA72 integrated working world, evidence and exact playable rollback."""
from pathlib import Path
import json,hashlib,zipfile,shutil,subprocess
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coast-column';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not subprocess.check_output(['powershell','-NoProfile','-Command',"Get-Process | Where-Object { $_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR)' } | Select-Object -ExpandProperty Id"],text=True).strip()
saved=read(H/'assets-verified-7848.json');fresh=read(H/'assets-verified-12600.json');assert saved['packages']==fresh['packages'] and len(fresh['packages'])==8
assert read(H/'study-fresh.json')['result']=='COAST_WORKING_MAP_FRESH_VERIFIED';assert read(H/'study-manifest.json')['map_sha256']==read(H/'study-fresh.json')['map_sha256']
b=read(H/'baseline.json');pins=read(H/'protected-before.json')
for row in pins+b['external_files']:
 p=Path(row['path']);p=p if p.is_absolute() else R/p;assert sha(p)==row['sha256'],str(p)
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for path,digest in fresh['packages'].items():assert sha(R/'unreal/SeaplaneVR/Content'/path)==digest
atlas=read(H/'atlas-manifest.json');assert sha(H/'depth-atlas.npz')==atlas['arrays_sha256'] and sha(H/'T_CoastShelf03_Bathymetry.png')==atlas['image_sha256'];assert read(H/'atlas-verification.json')['result']=='SHELF03_DEPTH_PRESERVATION_PASS'
write(H/'preservation.json',dict(result='COAST_COLUMN_PRESERVATION_PASS',protected_rows=len(pins),protected_unique=len({x['path'] for x in pins}),external=len(b['external_files']),selectors=2,trial_packages=8,production_map_exact=True,whole_goal_accepted=False))
for i in (1,2):assert read(B/f'aaa72-close-{i}'/'result.json')['result']=='COAST_NATIVE_CLOSED'
write(H/'ownership-released.json',dict(result='ALL_OWNERS_RELEASED',native=[7848,12600],blender=[],production_restored=True,whole_goal_accepted=False))
motion='aaa72-column-motion-approach-1';assert read(B/motion/'result.json')['result']=='WATER_MOUTH1_MOTION_RESTORED';assert len(read(B/motion/'capture-times.json'))==59
write(H/'motion-review.json',dict(run=motion,frames=59,actually_viewed=[5,29,56],findings='Offshore arch approach transitions to turquoise inner lagoon. Strong flat sea band and outlined reflections persist in sampled entrance view. Three samples only; no all-frame, played or headset acceptance.',transport_note='Client exited0 after restore, then reported session termination202. Later serial MCP calls succeeded.'))
assert read(H/'timing-summary.json')['result']=='COAST_COLUMN_ABAB_METRICS_VERIFIED'
logs=[]
for gate in ('aaa72-coast-column-native-1','aaa72-coast-column-native-2'):
 lines=(R/'gates/mcp'/gate/'editor.log').read_text(errors='replace').splitlines();fail=[dict(line=i+1,text=line) for i,line in enumerate(lines) if 'Failed to compile Material' in line];assert all('/Engine/BufferVisualization/CustomDepthWorldUnits.' in x['text'] for x in fail);logs.append(dict(gate=gate,compile_failures=fail,session_errors=[dict(line=i+1,text=line) for i,line in enumerate(lines) if 'Unknown session id' in line],fatal=[line for line in lines if 'Fatal:' in line]))
write(H/'log-review.json',dict(result='EXISTING_ENGINE_DEBUG_SHADER_FAILURE_RETAINED',logs=logs,new_water_compile_errors={k:v['compile_errors'] for k,v in read(H/'water-manifest.json')['candidates'].items() if k in ('AtlasShelf03','ColumnShelf03','RayColumn03')}))
stills=[('before-entrance','entrance'),('before-entrance-warm','entrance'),('atlas-entrance','entrance'),('column-entrance','entrance'),('column-coast','coast'),('raycolumn-entrance','entrance'),('raycolumn-coast','coast'),('column-aerial','aerial'),('column-arch','arch'),('column-patch','patch'),('dry-patch','patch'),('column-inner','inner'),('shadow-patch','patch'),('shadow-entrance','entrance'),('working-coast','coast')];images=[]
for run,view in stills:
 p=B/f'aaa72-{run}-1'/f'{view}.png';target=A/(p.parent.name+'-'+p.name);assert p.exists() and not target.exists();shutil.copy2(p,target);images.append(dict(file=target.name,sha256=sha(p),source=str(p),actually_viewed=True,water_hidden=run in ('dry-patch','shadow-patch'),transient_water_missing=run=='before-entrance'))
for index in (5,29,56):
 p=B/motion/f'native-{index:03d}.png';target=A/(p.parent.name+'-'+p.name);shutil.copy2(p,target);images.append(dict(file=target.name,sha256=sha(p),source=str(p),actually_viewed=True))
archive=A/'raw-evidence.zip';assert not archive.exists();entries=[];folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa72-*')) if p.is_dir()]+[('control/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa72-coast-column-native-*')) if p.is_dir()]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist()))
 for row in entries:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
write(A/'evidence-manifest.json',dict(result='AAA72_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed_images=images,whole_goal_accepted=False))
write(H/'evidence-index.json',dict(audit=str(A),manifest_sha256=sha(A/'evidence-manifest.json'),viewed_images=images,whole_goal_accepted=False))
note='''**AAA72 — integrated coastal working scene saved; playable remains AAA66.**
Previous c3407601 was PROGRESS. Exact shelf03 geometry reused; no Blender or cliff edit.
A1024-square bathymetry map combines native-verified shelf03 triangles with the
production bed atlas:113,412raw pixels change.47,446lagoon-core and13,300central-passage
pixels remain exact in raw AND filtered depth. This is data preservation, not gameplay.
AtlasShelf03 only replaces the texture and leaves the visible band. ColumnShelf03 also
uses actual vertical column depth outside the lagoon instead of a6-18m artificial
transition to45m. It reduces the broad cyan band but loses rock visibility at oblique
angles. RayColumn03 keeps nearer scene-hit depth: more visible rock, but exposes a
large angular underwater skirt. None establishes final coast/refraction acceptance.
ColumnShelf03 is saved as a PROVISIONAL integrated working revision with shelf03 and
shelf shadows enabled, not accepted as a final visual solution. Its tradeoff remains open.
Working map: /Game/SeaplaneVR/Islands/Island02/CoastColumn_V1Trial/L_Island02CoastIntegration01
SHA c458463c14b23cfd60d5670134e7aaf4f7d4692188fe643b1d0b28cb1a20ef6c;595actors.
Original594actors match except the declared water binding; one shelf actor is added.
Actual close inspection locates the bright patch on the shelf near local[66.45,56.20,-3.05]m.
Native complex trace hits it at world[242687.841,312508.630,-305.005]cm; its normal faces
the sun (dot.536), and the1000m sun ray is unobstructed. Enabling shelf shadows leaves
the patch. This supports a naturally lit cap; do not blindly resculpt it to hide the light.
Collision rays are not a complete shadow-map or shader-radiance proof.
15stills viewed, including1transient missing-water frame and its warmed replacement.
59native approach frames retained; only005/029/056viewed. Lagoon remains turquoise.
ABAB600frames each, identical visible03/shadows: ClearShelf04/ColumnShelf03 twice.
GPU medians10.707/10.718/10.869/10.572ms;p9511.262/12.124/11.973/10.953ms.
No consistent cost increase established at that mono camera; no VR90/speedup claim.
All3new water materials compile without reported errors. Existing Unreal
CustomDepthWorldUnits debug shader fails during screenshots; log retained. Motion
client session-cleanup202 follows successful restore; subsequent native calls succeeded.
Native7848 saved/reopened the working world;12600 fresh-verified the full595actor scene
and8packages (3material pairs,texture,map). Production restored, both owners closed.
487unique protected files/506pin rows,31external files and2launch selectors exact.
Both launchers remainAAA66 new-island-canopy-1;18.5m/82board jetty preserved.
**Next:** use this saved working scene for the next integrated beach/canopy art review
against references at walking/waterline height. Keep the coast's oblique clarity/skirt
issue NI-V56-BED-01 open and compare ColumnShelf03 with retained ClearShelf04 before
any production promotion. Do not spend another turn repeating full-water darkening or
blind bright-patch resculpting. Improve the full environment, then resolve the remaining
coast tradeoff in that context, verify actual arrival/taxi/escape and package the result.
Read coast-column-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-coast-column/README.md).
NI-V56-CANOPY-01 and full trees/beach/water art remain OPEN. NI-AAA ACTIVE; PROGRESS.
'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA72 in progress');end=s.index('**AAA71 —',start);s=s[:start]+note+'\n'+s[end:];s=s.replace('AAA71 fractured rock shelf retained unassigned; entrance integration next.','AAA72 integrated coastal working scene saved; beach/canopy integration next.');p.write_text(s,encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA71 —');p.write_text(s[:start]+note+'\n'+s[start:],encoding='utf-8')
extra='''
## Reproduction and limits

Official serial Unreal MCP performed imports, shader changes, captures and SaveAs.
Host numerical rasterization follows the existing depth-data pipeline; no asset/scene
mutations used host Unreal or Blender. No source geometry, C++ or Blueprints changed.
The combined atlas is the minimum of old measured depth and rasterized actual shelf03,
filtered with the existing0.75pixel kernel and square-root8-bit depth encoding.
Preservation tests cover a60m core circle and24m centre passage, not every lagoon pixel.
Texture dimensions, addressing, compression, gamma and streaming match the inherited
depth texture. Full recorded material graphs prove only declared texture/code changes.

INSPECT starts from clean production. APPLY reuses03; SELECT_ColumnShelf03 plus
SHELF_SHADOW_ON reconstructs the working candidate. VERIFY_STUDY loads the saved map,
compares its complete recorded world, then restores production. It is intentionally
not an editing opener. Future working-scene edits should use an explicit new helper
that inspects that saved map and produces a versioned successor, preserving rollback.
SAVE_STUDY is one-shot; do not rerun prepare.py or PREPARE/REFINE over saved artifacts.
Source03/source02, all previous materials and the production world are protected.

The bright cap was initially a suspected defect. Close images plus source/light rays
change the next action: preserve the actual cap unless integrated review gives a clear
art reason to alter it. The actual sun path supports illumination, not exhaustive
rendering diagnosis. Cast-shadow true affects only the added shelf and does not fix
the oblique water boundary. RayColumn03 is not the working material because the lower
skirt dominates; ColumnShelf03 is provisional because oblique clarity is reduced.

59moving frames do not imply59frames inspected. Only005/029/056were reviewed.
The measured ABAB changes only water with the same shelf/shadows. It does not measure
the shelf's marginal shadow cost or packaged/headset performance. No new played
arrival, seaplane clearance, collision route, physical headset or final user approval.
No current playable package/launcher change. Accepted cliffs and half-length rickety
jetty remain exact. Complete trees/beach/water integration is still required.
'''
(H/'AUTHORING.md').write_text('# Integrated measured coast — AAA72\n\n'+note+extra,encoding='utf-8')
write(H/'visual-review.json',dict(decision='save_provisional_integrated_working_scene_not_production',working='ColumnShelf03 on existing CoastShelf03 with cast_shadow true',limits='Oblique clarity tradeoff; angular skirt in RayColumn03; final reference art remains open',bright_patch='Actual raised cap with unobstructed sun ray; preserve geometry pending integrated review',stills_viewed=15,motion_frames_viewed=[5,29,56],whole_goal_accepted=False))
(A/'README.md').write_text('# Integrated coastal working scene — AAA72\n\n'+note+'\n![Working coast](aaa72-working-coast-1-coast.png)\n\n![Inner lagoon](aaa72-column-inner-1-inner.png)\n\n![Close dry cap](aaa72-shadow-patch-1-patch.png)\n\n'+str(len(entries))+'raw records retained;15stills and3sampled moving frames viewed. Working scene only, not a playable delivery.\n',encoding='utf-8')
print(json.dumps(dict(raw_records=len(entries),viewed_images=len(images),packages=8,preservation='PASS')))
