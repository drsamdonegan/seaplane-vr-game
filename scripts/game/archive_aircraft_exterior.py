"""Archive the saved aircraft exterior and its source/native evidence."""
from pathlib import Path
import hashlib,json,shutil,subprocess,zipfile
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/audits/2026-09-08-aircraft-exterior';WORK=ROOT/'gates/aircraft-exterior'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
p=read(ROOT/'scripts/game/aircraft_exterior.json');source=ROOT/p['source_directory'];m=read(source/'manifest.json');assert p['stage']=='SAVED_PARTIAL' and p['visual_cycles_used']==1 and not (OUT/'evidence.zip').exists()
assert sha(ROOT/p['source_blend'])==p['source_sha256'] and sha(source/'manifest.json')==p['source_manifest_sha256'] and all(sha(source/k)==v for k,v in m['files'].items())
assert not read(WORK/'source-1/exit.json')['present']
for folder in ['editor-1','fresh-1']:
    r=read(WORK/folder/'exit.json');assert r['process_absent'] and r['normal_exit']
fresh=read(ROOT/'gates/mcp/aircraft-exterior-fresh-audit-1/result.json');saved=read(ROOT/p['saved_receipt']);assert fresh['result']=='AIRCRAFT_EXTERIOR_AUDIT_PASS' and fresh['pid']!=saved['pid'] and fresh['actors']==335 and not fresh['dirty_after']
content=ROOT/'unreal/SeaplaneVR/Content';actual={f.relative_to(content).as_posix():sha(f) for f in content.rglob('*') if f.suffix in ['.uasset','.umap']};assert actual==fresh['packages']==saved['packages'] and len(actual)==1234
before=read(ROOT/p['baseline_packages']);assert [k for k in before if before[k]!=actual[k]]==['SeaplaneVR/Maps/L_IslandJourney_V1.umap'];native=read(WORK/'native-verification.json');assert native['result']=='PASS' and set(actual)-set(before)==set(native['candidate_packages']) and len(native['candidate_packages'])==13
unrelated=read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json');assert all(sha(ROOT/k)==v for k,v in unrelated.items())
builder='unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py';assert (ROOT/builder).read_bytes().startswith(subprocess.check_output(['git','show','113b0489:'+builder],cwd=ROOT))
for folder,count in [('before-1',6),('preview-1',6),('final',2)]:
    images=list((WORK/folder).glob('*.png'));assert len(images)==count
    for f in images:
        meta=read(f.with_suffix('.json'));assert meta['cameraFOV']==90 and not meta['labeledActors'] and meta['grid']['spacingCm']==0
        with Image.open(f) as im:assert im.size==(2038,788)
for name in ['boarding-close','aircraft-three-quarter']:
    shutil.copyfile(WORK/'final'/(name+'.png'),OUT/(name+'.png'));shutil.copyfile(WORK/'before-1'/(name+'.png'),OUT/('before-'+name+'.png'))
write(OUT/'preservation.json',dict(result='SAVED_PARTIAL_FRESH_VERIFIED',actors=335,packages=1234,unchanged_prior_non_map_packages=1220,changed_visual_components=9,new_packages=native['candidate_packages'],map_sha256=actual['SeaplaneVR/Maps/L_IslandJourney_V1.umap'],unrelated_preserved=unrelated,visual_cycles_used=1,maximum_visual_cycles=3,original_physics_controls_traversal_observations_preserved=True,AAA_accepted=False))
shutil.copyfile(WORK/'native-verification.json',OUT/'native-correspondence.json')
files=list(WORK.rglob('*'))+list(source.rglob('*'))
for folder in sorted((ROOT/'gates/mcp').glob('aircraft-exterior-*')):files+=list(folder.rglob('*'))
files+=[ROOT/builder,Path(__file__),OUT/'DECISIONS.md']+[ROOT/'scripts/game'/name for name in ['aircraft_exterior.json','inspect_aircraft_exterior.py','prepare_aircraft_exterior_uv.py','bake_aircraft_exterior.py','export_aircraft_exterior.py','verify_aircraft_exterior_fbx.py','aircraft_exterior_native.py','verify_aircraft_exterior_native.py','measure_aircraft_retriangulation.py','capture_environment_views.ps1','canopy_fbx.py']]
files=sorted(set(f for f in files if f.is_file()));known_helpers={sha(f) for f in files if f.suffix=='.py'}
for receipt in (ROOT/'gates/mcp').glob('aircraft-exterior-*/result.json'):assert read(receipt)['helper_sha256'] in known_helpers,'Missing executed native helper '+str(receipt)
inventory={f.relative_to(ROOT).as_posix():dict(bytes=f.stat().st_size,sha256=sha(f)) for f in files}
with zipfile.ZipFile(OUT/'evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in files:z.write(f,f.relative_to(ROOT).as_posix())
with zipfile.ZipFile(OUT/'evidence.zip') as z:
    for name,row in inventory.items():
        b=z.read(name);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
write(OUT/'index.json',dict(files=inventory,evidence_zip_sha256=sha(OUT/'evidence.zip')));print(json.dumps(dict(payloads=len(files),bytes=sum(r['bytes'] for r in inventory.values()),map_sha256=actual['SeaplaneVR/Maps/L_IslandJourney_V1.umap'])))
