"""Record the bounded beach revision and preserve the playable and prior working scenes."""
from pathlib import Path
import json,hashlib,subprocess,zipfile,shutil,gzip
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-beach-integration';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not subprocess.check_output(['powershell','-NoProfile','-Command',"Get-Process | Where-Object { $_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR)' } | Select-Object -ExpandProperty Id"],text=True).strip()
assert not (H/'preservation.json').exists()
b=read(H/'baseline.json');pins=read(H/'protected-before.json');saved=read(H/'study-manifest.json');fresh=read(H/'study-fresh.json');assert saved['map_sha256']==fresh['map_sha256'];assert fresh['actors']==607
for row in pins+b['external_files']:
 p=Path(row['path']);p=p if p.is_absolute() else R/p;assert sha(p)==row['sha256'],str(p)
for path,digest in b['unrelated'].items():assert sha(R/path)==digest,path
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
assert sha(R/'unreal/SeaplaneVR/Content'/(saved['map'][6:]+'.umap'))==saved['map_sha256']
assert sha(H/'study-world.json.gz')==saved['world_sha256']
dependencies=[]
for name in ['SM_ShoreBoulder_01','SM_ShoreLedge_01']:
 for path in [R/'unreal/SeaplaneVR/Content/SeaplaneVR/Environment/ShoreRockLightmaps_V1'/(name+'.uasset'),R/'artifacts/environment/shore-rock-lightmaps-v1'/(name+'.blend')]:
  rel=path.relative_to(R).as_posix();digest=sha(path);pointer=subprocess.check_output(['git','show',b['parent']+':'+rel],cwd=R);assert ('oid sha256:'+digest).encode() in pointer;dependencies.append(dict(path=rel,sha256=digest,unchanged_from_parent=True))
for path in [R/'artifacts/environment/shore-rocks-v1/placement-geometry.json']:
 rel=path.relative_to(R).as_posix();assert subprocess.check_output(['git','show',b['parent']+':'+rel],cwd=R)==path.read_bytes();dependencies.append(dict(path=rel,sha256=sha(path),unchanged_from_parent=True))
write(H/'retained-source-dependencies.json',dependencies)
write(H/'preservation.json',dict(result='BEACH_INTEGRATION_PRESERVATION_PASS',protected_rows=len(pins),protected_unique=len({x['path'] for x in pins}),external=len(b['external_files']),unrelated_tracked=len(b['unrelated']),selectors=2,production_map_exact=True,aaa72_map_exact=True,whole_goal_accepted=False))
for i in (1,2):assert read(B/f'aaa73-close-{i}'/'result.json')['result']=='BEACH_NATIVE_CLOSED'
write(H/'ownership-released.json',dict(result='ALL_OWNERS_RELEASED',native=[14916,8956],blender=[],production_restored=True,whole_goal_accepted=False))
metrics=read(H/'timing-summary.json');assert metrics['result']=='BEACH_TALUS_ABAB_METRICS_VERIFIED'
motion=read(B/'aaa73-beach-motion-1/result.json');assert motion['result']=='WATER_MOUTH1_MOTION_RESTORED';assert len(read(B/'aaa73-beach-motion-1/capture-times.json'))==34
logs=[]
for i in (1,2):
 p=R/f'gates/mcp/aaa73-beach-integration-native-{i}/editor.log';lines=p.read_text(errors='replace').splitlines();fail=[dict(line=j+1,text=line) for j,line in enumerate(lines) if 'Failed to compile Material' in line];assert all('/Engine/BufferVisualization/CustomDepthWorldUnits.' in x['text'] for x in fail);logs.append(dict(file=str(p),material_compile_failures=fail,fatal=[line for line in lines if 'Fatal:' in line]))
write(H/'log-review.json',dict(result='EXISTING_ENGINE_DEBUG_SHADER_FAILURE_RETAINED',new_materials_authored=0,logs=logs,motion_transport_note='Capture client exited 0 after exact scene restoration, then reported session termination 202. Subsequent official MCP calls succeeded.'))
A.mkdir(parents=True,exist_ok=True);images=[]
stills=[('before-beach-broad','beach_broad'),('before-beach-detail','beach_detail'),('before-grass-mid','grass_mid'),('before-beach-water','beach_to_water'),('before-canopy','canopy_pilot_close'),('talus-grass-mid','grass_mid'),('limestone-grass-mid','grass_mid'),('limestone-beach-broad','beach_broad'),('limestone-close','talus_close'),('limestone-east','talus_east'),('fresh-east','talus_east')]
sources=[B/f'aaa73-{run}-1'/f'{view}.png' for run,view in stills]+[B/'aaa73-beach-motion-1'/f'native-{i:03}.png' for i in (5,17,31)]
for p in sources:
 target=A/(p.parent.name+'-'+p.name);assert not target.exists();shutil.copy2(p,target);images.append(dict(file=target.name,source=str(p),sha256=sha(p),actually_viewed=True))
write(A/'images.json',images)
review=dict(decision='retain_working_revision',whole_goal_accepted=False,actors_added=12,geometry_or_material_assets_modified=0,observed='Sparse three-group fallen limestone gives scale variety to the back beach. Original brown scan material rejected; inherited limestone binding fits the surrounding wall. Sand, grass, tent, shortened jetty, cliffs and all water remain exact. No new beach clutter in the central landing strip.',limitations=['Broad uniform shore lip and water read remain unresolved.','Canopy pilot close view still shows pointed hard leaf edges and dense repeated leaf shapes.','Camp silhouette remains simple.','Motion footage has 34 native frames; only 005/017/031 inspected. No all-frame, played or stereo approval.'],motion_frames=34,motion_frames_viewed=[5,17,31],stills_viewed=11)
write(H/'visual-review.json',review)
entries=[];archive=A/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa73-*')) if p.is_dir()]+[('control/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa73-beach-integration-native-*')) if p.is_dir()]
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
summary=f'''**AAA73 — beach limestone detail saved in the integrated working scene.**
Previous 8802bfad was PROGRESS. Fresh walking/waterline/canopy views reviewed against
the compact references. Added 12 retained scanned rocks in three sparse cliff-foot groups;
original brown scan materials rejected, existing LagoonShore01 used on the new rocks.
All 595 prior actors remain exact. No cliff/terrain, tree, grass, camp, jetty, water,
lighting, C++, Blueprint or original mesh/material asset changes. Jetty remains 18.5m
with 82 uneven split boards; do not halve it again.
Working map: {saved['map']}
SHA {saved['map_sha256']};607actors.
12 native collision controls pass. 1,587 open-edge source samples and 81 closed-rock
support samples seated on native terrain; minimum12cm burial. Conservative bounds stay
outside the central jetty strip, berth water and tent. This is not a played route proof.
11 stills viewed;34 moving editor frames retained,005/017/031 viewed. No stereo claim.
Same-camera ABAB600frames hidden/visible: GPU medians8.159/8.168/8.177/8.120ms;
p959.691/8.794/9.471/8.745ms; draws448/458. No consistent GPU increase at this view.
Native14916 saved/reopened;fresh8956 verified all607 actors and the map hash;both closed.
Existing CustomDepthWorldUnits debug shader compilation failure retained in log audit;
no new shaders. Motion client cleanup202 followed successful restore; later MCP worked.
Production and AAA72 rollback maps, protected sources,31external files,19unrelated
tracked files and both launchers preserved. Playable remainsAAA66 new-island-canopy-1.
This is modest beach-detail progress, not final AAA/reference parity or a new package.
**Next:** continue from the607-actor working map. Prioritize the still-visible close
foliage silhouettes/edge treatment (NI-V56-CANOPY-01) in an integrated moving view;
inspect current TwigContinuity/MidHold01 sources before changing them. Avoid replacing
them from an old master. Then resolve the retained ColumnShelf03 coast clarity/skirt
tradeoff (NI-V56-BED-01), compare ClearShelf04 in this full scene, verify actual
arrival/taxi/escape and package the coherent result. Do not repeat full-water darkening
or blindly resculpt the already-probed lit shelf cap. Beach/camp/full NI-AAA remain open.
Read beach-integration-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-beach-integration/README.md).
NI-AAA ACTIVE; PROGRESS; no blocker.

'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');assert '**AAA73 —' not in text;index=text.index('**AAA72 —');text=text[:index]+summary+text[index:];text=text.replace('AAA72 integrated coastal working scene saved; beach/canopy integration next.','AAA73 integrated beach working scene saved; close foliage next.');p.write_text(text,encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the single top NEW-ISLAND block in GAME-STATE.\n\n'+summary+'Historical checkpoints and protected delivery details remain in GAME-STATE. The current playable is AAA66; the separate AAA73 map is the art continuation, with provisional AAA72 coastal water.\n',encoding='utf-8')
(A/'README.md').write_text('# AAA73 — integrated beach detail\n\n'+summary+'\n## Native comparisons\n\n![Before](aaa73-before-grass-mid-1-grass_mid.png)\n\n![Retained limestone](aaa73-limestone-grass-mid-1-grass_mid.png)\n\n![Fresh saved scene](aaa73-fresh-east-1-talus_east.png)\n\nThe original brown-rock preview is retained as a rejected material pairing. Raw evidence includes four failed preflight attempts before any actors were spawned, all captures, complete native logs and the four timing CSVs. The first two failures lack the later diagnostic detail; the last two identify pieces with less than10cm exposed height. Configuration changes corrected them without weakening the guard.\n',encoding='utf-8')
p=H/'AUTHORING.md';text=p.read_text();text=text.replace('Status: native inspection in progress. No new visual assets authored yet.','Status: saved/fresh-verified working map; production/playable remains AAA66.\n\n'+summary+'\nReproduction: prepare.py is a one-shot baseline/dispatcher setup and must not be rerun. OPEN verifies AAA72; SURVEY records native terrain and mesh facts; APPLY_TALUS queries all supports before spawning the12 new actors; LIMESTONE changes their material slots only. CONTACT checks actual collision and support/bounds. SAVE_STUDY saves a new607-actor map. Fresh OPEN then VERIFY_STUDY loads it without changing source assets. CLOSE restores production and releases the owner. Use a successor version for further edits.\n\nThe rock geometry is reused from the protected ShoreRockLightmaps_V1 meshes and corresponding Blender sources. talus-config.json and talus-placement.json are the new authored layout; retained-source-dependencies.json pins the originals against the parent commit. No new geometry export or shader is required.\n');p.write_text(text,encoding='utf-8')
print(json.dumps(dict(result='AAA73_RECORDED',images=len(images),raw_records=len(entries),map_sha256=saved['map_sha256'])))
