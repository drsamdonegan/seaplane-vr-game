"""Archive EF6 second-cycle pier source, native review and corrected persistence."""
from pathlib import Path
import gzip,hashlib,json,shutil,subprocess,zipfile
from PIL import Image

ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/audits/2026-09-08-pier-structure';WORK=ROOT/'gates/pier-structure'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
OUT.mkdir(parents=True,exist_ok=True);assert not (OUT/'evidence.zip').exists()
p=read(ROOT/'scripts/game/pier_structure.json');source=ROOT/p['source_directory'];manifest=read(source/'manifest.json')
assert p['stage']=='SAVED_PARTIAL' and p['existing_EF6_visual_cycles_used']==2 and p['visual_verdict']=='IMPROVED'
assert all(sha(source/k)==v for k,v in manifest['files'].items()) and sha(ROOT/p['source_blend'])==p['source_sha256']
assert read(WORK/'source-1/process-exit.json')['process_absent']
for name in ['native-1','fresh-1','fresh-2']:
    r=read(WORK/name/'editor-exit.json');assert r['normal_exit'] and r['process_absent']
final=read(ROOT/'gates/mcp/pier-structure-fresh-audit-2/result.json');saved=read(ROOT/p['saved_packages'])
assert final['result']=='PIER_STRUCTURE_AUDIT_PASS' and final['pid']!=saved['pid'] and not final['dirty_after'] and final['actors']==335
before=read(ROOT/p['baseline_packages']);content=ROOT/'unreal/SeaplaneVR/Content'
actual={f.relative_to(content).as_posix():sha(f) for f in content.rglob('*') if f.suffix in ['.uasset','.umap']}
assert actual==final['packages']==saved['packages'] and len(actual)==1221
assert [k for k in before if before[k]!=actual[k]]==['SeaplaneVR/Maps/L_IslandJourney_V1.umap']
assert set(actual)-set(before)=={'SeaplaneVR/Environment/PierStructure_V1/SM_Pier_Understructure.uasset'}
unrelated=read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json');assert all(sha(ROOT/k)==v for k,v in unrelated.items())
builder='unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py'
assert (ROOT/builder).read_bytes().startswith(subprocess.check_output(['git','show','80239515:'+builder],cwd=ROOT))
native=read(WORK/'native-readback-check.json');assert native['result']=='PASS' and native['mesh_sha256']==actual['SeaplaneVR/Environment/PierStructure_V1/SM_Pier_Understructure.uasset']
for folder,count in [('baseline',6),('cycle-2',6),('final',2)]:
    images=list((WORK/folder).glob('*.png'));assert len(images)==count
    for file in images:
        meta=read(file.with_suffix('.json'));assert meta['cameraFOV']==90 and not meta['labeledActors'] and meta['grid']['spacingCm']==0
        with Image.open(file) as im:assert im.size==(2038,788)
for name in ['shore-side','water-side']:
    shutil.copyfile(WORK/'final'/(name+'.png'),OUT/(name+'.png'))
    shutil.copyfile(WORK/'baseline'/(name+'.png'),OUT/('before-'+name+'.png'))
write(OUT/'preservation.json',dict(result='SAVED_PARTIAL_FRESH_VERIFIED',actors=335,prior_actor_observations_preserved=334,
    packages=1221,unchanged_prior_non_map_packages=1219,new_assets=['SeaplaneVR/Environment/PierStructure_V1/SM_Pier_Understructure.uasset'],
    map_sha256=actual['SeaplaneVR/Maps/L_IslandJourney_V1.umap'],mesh_sha256=native['mesh_sha256'],unrelated_preserved=unrelated,
    EF6_visual_cycles_used=2,maximum_EF6_visual_cycles=3,NoCollision_profile_persists=True,default_collision_inheritance_disabled=True,
    original_walk_physics_and_gangway_components_preserved=True,AAA_accepted=False))
shutil.copyfile(WORK/'native-readback-check.json',OUT/'native-correspondence.json')
files=list(WORK.rglob('*'))+list(source.rglob('*'))
for folder in sorted((ROOT/'gates/mcp').glob('pier-structure-*')):files+=list(folder.rglob('*'))
files+=[ROOT/builder,Path(__file__)]+[ROOT/'scripts/game'/n for n in ['pier_structure.json','author_pier_structure.py','export_pier_structure.py','pier_structure_native.py','verify_pier_structure_native.py','environment_pier_finish.json','environment_pier_finish.py','capture_environment_views.ps1']]
files=sorted(set(f for f in files if f.is_file()));inventory={f.relative_to(ROOT).as_posix():dict(bytes=f.stat().st_size,sha256=sha(f)) for f in files}
with zipfile.ZipFile(OUT/'evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in files:z.write(f,f.relative_to(ROOT).as_posix())
with zipfile.ZipFile(OUT/'evidence.zip') as z:
    for name,row in inventory.items():
        b=z.read(name);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
write(OUT/'index.json',dict(files=inventory,evidence_zip_sha256=sha(OUT/'evidence.zip')))
print(json.dumps(dict(payloads=len(files),bytes=sum(v['bytes'] for v in inventory.values()),map_sha256=actual['SeaplaneVR/Maps/L_IslandJourney_V1.umap'])))
