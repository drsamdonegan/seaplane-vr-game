"""Preserve reviewed evidence and exact continuation state; not AAA completion."""
from pathlib import Path
import json,hashlib,subprocess,zipfile,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-leaf-silhouette';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not subprocess.check_output(['powershell','-NoProfile','-Command',"Get-Process | Where-Object { $_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR)' } | Select-Object -ExpandProperty Id"],text=True).strip()
b=read(H/'baseline.json');pins=read(H/'protected-before.json');saved=read(H/'study-manifest.json');fresh=read(H/'study-fresh.json');assert saved['map_sha256']==fresh['map_sha256'] and fresh['actors']==607
for row in pins+b['external_files']:
 p=Path(row['path']);p=p if p.is_absolute() else R/p;assert sha(p)==row['sha256'],str(p)
for path,digest in b['unrelated'].items():assert sha(R/path)==digest,path
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
assert sha(R/'unreal/SeaplaneVR/Content'/(saved['map'][6:]+'.umap'))==saved['map_sha256'];assert sha(H/'study-world.json.gz')==saved['world_sha256']
for pid in (21740,24244):
 proof=read(H/f'asset-verification-{pid}.json');assert len(proof['packages'])==20
 for row in proof['packages']:assert sha(R/'unreal/SeaplaneVR/Content'/(row['path'].split('.')[0][6:]+'.uasset'))==row['sha256']
for i in (1,2):assert read(B/f'aaa74-close-{i}/result.json')['result']=='LEAF_NATIVE_CLOSED'
write(H/'preservation.json',dict(result='LEAF_SILHOUETTE_PRESERVATION_PASS',protected_rows=len(pins),protected_unique=len({x['path'] for x in pins}),external=len(b['external_files']),unrelated_tracked=len(b['unrelated']),selectors=2,production_map_exact=True,aaa73_map_exact=True,whole_goal_accepted=False))
write(H/'ownership-released.json',dict(result='ALL_OWNERS_RELEASED',native=[21740,24244],production_restored=True,whole_goal_accepted=False))
metrics=read(H/'timing-summary.json');assert metrics['result']=='LEAF_EDGE_ABAB_METRICS_VERIFIED'
motions={'aaa74-original-close-motion-1':[18],'aaa74-edge-close-motion-2':[5,18,32],'aaa74-fresh-approach-motion-1':[4,14,26]};counts={}
for run in motions:
 assert read(B/run/'result.json')['result']=='WATER_MOUTH1_MOTION_RESTORED';counts[run]=len(read(B/run/'capture-times.json'))
logs=[]
for i in (1,2):
 p=R/f'gates/mcp/aaa74-leaf-silhouette-native-{i}/editor.log';lines=p.read_text(errors='replace').splitlines();fail=[dict(line=j+1,text=line) for j,line in enumerate(lines) if 'Failed to compile Material' in line];assert all('/Engine/BufferVisualization/CustomDepthWorldUnits.' in x['text'] for x in fail);logs.append(dict(file=str(p),material_compile_failures=fail,fatal=[line for line in lines if 'Fatal:' in line]))
write(H/'log-review.json',dict(logs=logs,notes=['Existing D3D11 CustomDepthWorldUnits debug shader failure retained. All 20 new material compile calls returned no errors.','Verification recompilation dirtied new trial materials. SAVE_COMPILED explicitly saved only those 20, retained prior/new hashes, then fresh read-only verification passed.','Motion clients returned cleanup202 after successful restoration; subsequent official MCP worked.','Evidence archive filled C drive; scoped source/audit/new-material directories moved to verified D-backed junctions. Failed partial archive retained outside checkpoint.']))
A.mkdir(parents=True,exist_ok=True)
stills=[('before-canopy-1','canopy_pilot_close'),('near-canopy-1','canopy_pilot_close'),('before-island-1','whole_island'),('all-island-1','whole_island'),('edge-island-1','whole_island'),('edge-close-2','canopy_pilot_close'),('edge-beach-1','beach_to_water')]
sources=[B/f'aaa74-{run}'/f'{view}.png' for run,view in stills]+[B/run/f'native-{i:03}.png' for run,frames in motions.items() for i in frames];images=[]
for p in sources:
 target=A/(p.parent.name+'-'+p.name)
 if target.exists():assert sha(target)==sha(p)
 else:shutil.copy2(p,target)
 images.append(dict(file=target.name,source=str(p),sha256=sha(p),actually_viewed=True))
write(A/'images.json',images)
write(H/'visual-review.json',dict(decision='retain_working_revision',whole_goal_accepted=False,observed='Coverage01 near edges soften, but all-LOD property-only coverage thins distant crowns too much. CoverageEdge02 restores fuller wooded rim with softer silhouettes. Beach/lagoon view remains cohesive. No added leaves, texture samples or geometry.',limitations=['Repeated pointed close leaf shapes and near/far density differences remain.','Only seven sampled motion frames inspected across 105 retained frames; not complete temporal/stereo approval.','Motion samples have different camera timings; not pixel-matched before/after.','Close canopy GPU around21.6ms remains expensive; no VR90 acceptance.','Coast clarity/skirt tradeoff, broad shore lip and camp fidelity remain open.'],stills_viewed=len(stills),motion_frames=counts,motion_frames_viewed=motions))
entries=[];archive=A/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa74-*')) if p.is_dir()]+[('control/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa74-leaf-silhouette-native-*')) if p.is_dir()]
 for prefix,folder in folders:
  for p in folder.rglob('*'):
   if p.is_file():
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(name=name,sha256=sha(p)))
 for phase in metrics['phases']:
  p=Path(phase['csv']);name='timing/'+p.name;z.write(p,name);entries.append(dict(name=name,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for row in entries:assert hashlib.sha256(z.read(row['name'])).hexdigest()==row['sha256']
write(A/'raw-evidence.json',dict(archive=archive.name,sha256=sha(archive),entries=entries))
summary=f'''**AAA74 — leaf edge coverage saved in the integrated working scene.**
Previous jetty-only response was NO PROGRESS for NI-AAA; resumed verified live21740.
Native inspection found all10leaf materials had alpha-to-coverage disabled despite
forward4xMSAA. This corrects the earlier LeafPolish assumption that coverage was active.
Property-only Coverage01 thins distant crowns and is rejected. CoverageEdge02 centres
a derivative-width mask transition on the original cutoff, preserving fuller crowns.
One Custom node/material, no extra texture samples. Original graph nodes/other outputs,
textures, 607actors/poses/geometry/LODs, water, lighting and18.5m jetty preserved.
39leaf bindings/1337plants changed;20versioned materials saved,10selected/10rollback.
Working map: {saved['map']}
SHA {saved['map_sha256']};607actors.
Saved/reopened21740;fresh24244 verified complete world and20material hashes/graphs.
Recompilation dirtied new trial materials; explicit bounded save recovered this, with
old/new hashes retained. Both owners restored production and closed; no Blender/C++/BP.
7stills and7sampled motion frames viewed,105motion frames retained. Close repeated leaf
shapes/near-far density remain; no final canopy/temporal/stereo/reference acceptance.
ABAB600frames GPU medians21.528/21.532/21.736/21.676ms,draws501allphases.
No consistent incremental GPU cost; close view remains expensive, not VR90 acceptance.
Protected sources/maps,31external,19unrelated tracked files and both launchers exact.
Playable remainsAAA66 new-island-canopy-1; this is a saved working revision only.
Existing CustomDepthWorldUnits debug shader error and motion cleanup202 retained.
**Next:** use this complete607actor map. Resolve NI-V56-BED-01 coast clarity/skirt by
comparing retained ColumnShelf03 and ClearShelf04 in the full scene, then verify actual
arrival/taxi/escape and package a coherent result. Do not repeat global water darkening,
blind resculpting of the probed sunlit shelf cap, or further tiny leaf shader trials.
NI-V56-CANOPY-01 remains open for close shape/transition/cost; retain current geometry.
Beach/camp/final reference review remain open. Read leaf-silhouette-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-leaf-silhouette/README.md).
NI-AAA ACTIVE; PROGRESS; no blocker.
'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8-sig');start=text.index('**AAA74 — leaf silhouette pass IN PROGRESS.**');end=text.index('**AAA73 —',start);text=text[:start]+summary+'\n'+text[end:];text=text.replace('AAA73 integrated beach working scene saved; close foliage next.','AAA74 integrated foliage/beach scene saved; coastal integration and playable delivery next.');p.write_text(text,encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the single top NEW-ISLAND block in GAME-STATE.\n\n'+summary,encoding='utf-8')
(H/'AUTHORING.md').write_text('# AAA74 — leaf silhouette source and continuation\n\n'+summary+'''
Authoritative source: coverage.py and prepared manifests record original10material
graphs, outputs, settings, new graph signatures and compile errors. No Blender input
or bitmap edit. Installed UE5.8 MaterialShared.cpp sets MATERIAL_USE_ALPHA_TO_COVERAGE
from bUseAlphaToCoverage; MaterialTemplate.ush uses it in the forward masked path.
Coverage02 adds pixel-derivative opacity remapping. Non-MSAA/shadow edge coverage can
also differ; do not claim the original binary mask coverage remains pixel-exact.
recompile-save.json records explicit save recovery; asset-verification-24244.json
is fresh read-only persisted graph/flag/hash proof. study-world.json.gz is the full
607actor expected scene. study.py never promotes production.
Native dispatch LEAF_SILHOUETTE1 in scripts/game/new_island_rock_patch_native.py.
New owner must be recorded in an aaa74-leaf-silhouette-native-* gate, then OPEN
verifies production/AAA73 before VERIFY_STUDY loads AAA74. CLOSE restores production.
Selection functions use pre-save component paths; don't invoke them on saved AAA74
without remapping/reinspection. No running callback or GPU owner at checkpoint.
''',encoding='utf-8')
(A/'README.md').write_text('# Leaf silhouette coverage — AAA74\n\n'+summary+'''
![Full island](aaa74-edge-island-1-whole_island.png)

![Close foliage](aaa74-edge-close-2-canopy_pilot_close.png)

![Beach and lagoon](aaa74-edge-beach-1-beach_to_water.png)

These are native Unreal working-scene captures, not a newly delivered package.
The baseline/property-only/derivative variants and seven actually reviewed motion
frames are retained beside this report. Raw evidence archive includes all frames,
control receipts, shader logs and timing CSVs. Exact hashes in the manifests.
''',encoding='utf-8')
attrs=R/'.gitattributes';text=attrs.read_text();text+='\n# AAA74 leaf silhouette coverage and native review\nartifacts/islands/island_02/leaf-silhouette-v001/** -text whitespace=cr-at-eol\nartifacts/islands/island_02/leaf-silhouette-v001/*.gz filter=lfs diff=lfs merge=lfs -text\ndocs/audits/new-island/2026-09-21-leaf-silhouette/** -text whitespace=cr-at-eol\ndocs/audits/new-island/2026-09-21-leaf-silhouette/*.png filter=lfs diff=lfs merge=lfs -text\ndocs/audits/new-island/2026-09-21-leaf-silhouette/*.zip filter=lfs diff=lfs merge=lfs -text\n';attrs.write_text(text)
print(json.dumps(dict(result='LEAF_SILHOUETTE_FINALIZED',images=len(images),raw_records=len(entries),protected=len(pins))))
